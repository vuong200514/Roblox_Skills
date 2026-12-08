# gameplay-design-and-feel — Consolidated Deep Craft Manual (100% Paid-SaaS-Free)


---
## Reference Module: `roblox-code`

# Roblox code that can be proven without Studio

> **First time on this machine?** Read `LOCAL.md` in this folder. If it does not exist, run the
> `roblox-skills-setup` skill (or copy `LOCAL.template.md` to `LOCAL.md` and fill it in).
> `LOCAL.md` holds your paths and tool locations; it is yours and is never shared.

The hard constraint on this platform is not the language, it is **feedback**. A
running Roblox game is close to uninspectable from outside: `capture_screenshot`
is edit-mode only, `execute_luau` only ever reaches the edit DataModel, and
`VirtualInputManager` is unavailable from plugin context. During a playtest, the
only channel back is `LogService`.

Everything below follows from that one fact. If the game cannot be watched while
it runs, then **as much of it as possible must be decidable while it sits still.**

```
write code on disk
  -> rojo build      does it parse and assemble?         ~1s
  -> lune run test    does the pure logic still hold?     no engine, no Studio
  -> selene           lint
  -> stylua --check   format
  -> rojo serve       Studio sees it     <- the FIRST time Studio is involved
  -> playtest         a human, plus LogService
```

Four gates before Studio. `scripts/check.py` runs them in that order and stops
at the first, because a project that will not build makes every later message
noise rather than signal.

---

## The five standing rules

These came out of a v1 post-mortem on a real game that had to be rebuilt. They
are not style preferences.

**1. Disk is the only source of truth.** Studio connects via `rojo serve`. Never
edit a script inside Studio, never `set_script_source` over MCP. MCP is for
geometry, inspection and screenshots. (v1 died of Studio-to-disk drift.)

**2. Pure logic lives in `src/shared/Core/`, Instances live at the edges.** If a
function can be written without touching an Instance, it must be. That is the
only reason any of this is testable at all.

**3. Gameplay and cross-client paths go through one `Net.luau`** of plain
RemoteEvents, every name declared in one place. Knit is lifecycle and DI
scaffolding, not transport. When you cannot watch the game run, the most
primitive debuggable transport wins.

**4. Cosmetics can never break gameplay.** Effects resolve async, fail inert,
every one pcall-isolated. (v1's grapple was killed by a tracer.)

**5. Every tunable lives in `src/shared/Config/`.** A balance pass must be a data
edit, never a code edit.

---

## Server authority

> The server owns the game. Clients own the display.

| Responsibility | Lives on |
|---|---|
| Game state: health, inventory, score, ownership | **Server** |
| Game logic: damage, purchases, spawning, scoring | **Server** |
| Validation and anti-cheat | **Server** |
| Input, camera, local UI, visual feedback | Client |

Every value that arrives from a client is a **request**. Validate type, then
range, then ownership, before it changes anything:

```lua
remote.OnServerEvent:Connect(function(player: Player, target: unknown)
	if typeof(target) ~= "Vector3" then return end
	local char = player.Character
	if not char or not char.PrimaryPart then return end
	if (target - char.PrimaryPart.Position).Magnitude > MAX_REACH then return end
	-- only now is it a fact
end)
```

The exception worth naming: movement in a fast first-person game is usually
client-authoritative because server-authoritative movement feels awful. That is
a deliberate, documented trade, not an oversight - but it means the *consequences*
of movement (scoring, elimination, rewards) must stay on the server.

---

## Start a project

```bash
python ~/.claude/skills/roblox-code/scripts/new_project.py "Coin Dash" \
    --dir ~/Projects/CoinDash
cd ~/Projects/CoinDash
aftman install && wally install
python ~/.claude/skills/roblox-code/scripts/check.py
```

That last command must print **all gates green** before any game code is written.
Verified on a clean scaffold: rojo build, 3 tests, selene and stylua all pass.
A scaffold that cannot clear its own gates hides the first real failure behind
noise, so step 0 of every build order is "the gates are green with nothing in
the game yet".

What the scaffold gives you: pinned toolchain (rojo 7.4.1, wally 0.3.2, selene
0.28.0, stylua 0.20.0, lune 0.8.9), Knit + Promise + Signal + Trove, the boot
pair, `Net.luau`, `GameConfig`, one worked Core module with its spec, the
headless runner, and a build stamp in both boot scripts.

---

## Check it

```bash
python ~/.claude/skills/roblox-code/scripts/check.py            # all gates
python ~/.claude/skills/roblox-code/scripts/check.py --fix      # let stylua rewrite
python ~/.claude/skills/roblox-code/scripts/check.py --skip-lint  # build + tests only
```

`rojo build` is the single highest-value command in Roblox development and it is
under-used: it parses every file and assembles the whole tree in about a second,
so it catches a syntax error, a bad `$path`, a file Rojo will not accept, and a
malformed instance file, all without Studio open.

---

## Writing a Core module and its spec

This is the shape that makes the gates worth having. Rules go in, Instances stay
out, and the spec pins the *intent*, not the implementation:

```lua
-- src/shared/Core/Flock.luau
-- Positions come in as flat x/z scalars, NOT Vector3. See the rule below.
function Flock.strays(xs: { number }, zs: { number }, cx: number, cz: number, radius: number): { number }
```

```lua
-- tests/Flock.spec.luau
local Flock = require("../src/shared/Core/Flock")

return {
	["a sheep exactly on the radius is not a stray"] = function()
		-- The boundary is the whole question: off by one here means the wolf
		-- takes a sheep the player was told was safe.
		assert(#Flock.strays({ 10 }, { 0 }, 0, 0, 10) == 0)
	end,
}
```

**Core modules take plain numbers, not Roblox datatypes.** Measured: `Vector3`
and `CFrame` are not globals in Lune, so a Core module that uses them cannot be
required by a spec at all. `require("@lune/roblox")` does provide them, but
importing it into the module under test defeats the point of Core being pure.
Pass `(x, y, z)` scalars across the boundary and build the `Vector3` at the edge,
in the Service or Controller. Every Core module on the reference project follows
this and it is the reason the suite runs at all.

A spec that restates the implementation is worth nothing. A spec that pins the
boundary a designer argued about is worth the whole suite.

More patterns, including the Knit service and controller shapes and the Net
transport: `references/patterns.md`.

---

## The traps that cost real days

Full detail with symptoms in `references/traps.md`. The short list, because
knowing these exist is most of the value:

**A remote payload has THREE ends.** Sender, server relay, receiver. Change the
arguments at one and the untouched middle silently drops every packet - no error
anywhere. Grep the arity across all three before believing a fix.

**Two Rojo connections duplicate every new file.** Two plugin connections create
each new ModuleScript twice, `Knit.AddControllers` then throws on the duplicate
name, and every controller dies at once. One server, one connect.

**ROJO OWNS ITS SUBTREE. A RUNTIME CHILD OF ONE IS DELETED ON THE NEXT CONNECT.**
Anything that must survive a sync has to live in the SOURCE Rojo serves - not in
code that creates it at runtime. This is not intermittent; it is what
reconciliation *is*. Measured 2026-09-09: a service dressed the map at runtime,
replacing 897 prop boxes with MeshParts. It worked - correct kinds, correct
placement, the map finally looked like a map. Then Rojo reconnected and every
tree vanished, because `Workspace.Map` is sourced from a file, and 897 instances
that are in the game and in no source file are, correctly, stale instances to
remove. It reads exactly like "Rojo is broken" and it is the opposite.

The trap underneath it: **`MeshId` is not settable from a Rojo `.model.json`
property table**, which is what pushes people to a runtime step in the first
place. The way out is not runtime - it is `.rbxmx`, Roblox's own XML model
format, where `MeshId` and `TextureID` are ordinary `<Content>` properties:

```xml
<Item class="MeshPart" referent="RBX1"><Properties>
  <Vector3 name="InitialSize"><X>5</X><Y>8.2</Y><Z>5</Z></Vector3>
  <Vector3 name="size"><X>10</X><Y>16.4</Y><Z>10</Z></Vector3>
  <Content name="MeshId"><url>rbxassetid://MESH_ID</url></Content>
  <Content name="TextureID"><url>rbxassetid://IMAGE_ID</url></Content>
</Properties></Item>
```

`InitialSize` is the mesh's NATURAL size and is what Roblox scales `size`
against; omit it and the mesh is stretched by whatever the importer guessed.
And **edit an rbxmx with an XML parser, never a regex** - a part carrying a
PointLight has a nested `<Item>`, so a flat scan produces unbalanced XML.
`rojo build` catches that, and is the reason to run it after any file rewrite.

**`ScaleTo` is a `Model` method, not a `MeshPart` one.** A MeshPart scales by
setting `.Size`. `clone:ScaleTo(n)` on a MeshPart throws on the first one it
touches - and no static check sees it, because it is a runtime member lookup.

**An established TCP connection is not a synced session.** An unaccepted "Would
you like to connect?" prompt blocked syncing for an entire session while
everything looked connected. That is what the build stamp in the boot scripts is
for: if that exact line is not in Output, Studio is not running your code and no
edit you make can possibly matter.

**A Knit method named the same as its cache field returns the function.** Silent,
type-checks fine, and the value you get back is a function rather than data.

**A bare `pcall` hides the throw.** Always capture and warn the error, or the
failure becomes invisible and you debug the wrong layer for an hour.

**A grounded Humanoid brakes scripted velocity to a stop.** Setting WalkSpeed to
0 is itself a brake, and `ChangeState(Freefall)` loses to the 240Hz state
machine. `SetStateEnabled(Running, false)` with a guaranteed restore is the only
thing that holds.

**`execute_luau` drops all output if the script yields.** Split it into two
calls, or schedule with `task.delay` and return immediately.

**A verifier that cannot find its target must FAIL, not pass.** A check scoped to
the wrong name reported green while 361 defects shipped underneath it. "Not
found" is a failure result.

---

## Anti-patterns

| Anti-pattern | Why it bites | Instead |
|---|---|---|
| `wait()`, `spawn()`, `delay()` | Deprecated scheduler, imprecise | `task.wait/spawn/delay/defer` |
| A number hardcoded in a Service | Balance passes become code changes | `src/shared/Config/` |
| Remote names as bare strings | Typos fail silently | Declared in `Net.luau` |
| Knit auto-remotes for gameplay | Undebuggable when play mode is opaque | `Net.luau` |
| Client-stored state | Exploitable by definition | Server |
| `require` inside a loop | Repeated resolution | Cache the reference |
| Deep `require` chains | Circular dependency hell | Knit's service locator |
| Unbounded `RunService.Heartbeat` work | Frame cost scales with players | Budget it, or use tags |

---

## When Studio is finally involved

`rojo serve`, then check the build stamp in Output. After that, the MCP is for
inspection only: `get_script_source` to confirm what Studio actually holds,
`grep_scripts` to find call sites, `get_output_log` for errors.

Two things to know about the boundary:

- `execute_luau`'s `require` is **cached**, so a changed module keeps running the
  old code. Verify via `.Source`, not by re-requiring.
- Play mode cannot be inspected. A human has to watch it, and the finding they
  bring back is real data - on one build, the only defect that mattered
  came from a playtest, not from any automated verification, because the test
  stage was not a faithful stand-in for a live player character.


---
## Reference Module: `roblox-architecture`

# Roblox Architecture

## Scope

Engine facts that decide where code runs, when it starts, what a `require` shares, and how places and servers connect. Remotes and replication payloads: `roblox-networking`; Parallel Luau cost and `SharedTable`: `roblox-performance`; teleport behavior in Studio tests: `roblox-debugging`; saving across a teleport: `roblox-data`.

"Field case" = seen in the owner's shipped games; re-test in your place.

## Traps (symptom -> cause -> fix)

- **Script never runs** -> a `Script` defaults to `RunContext.Legacy`: server only, and only in a server container (`ServerScriptService`, `Workspace`). In `ReplicatedStorage` it needs `RunContext = Client` or `Server`. `LocalScript` can't use RunContext.
- **`require` hangs or errors at boot** -> a cyclic require: the module guide says it errors (`Requested module was required recursively`), the class reference says the thread hangs with no error. Treat both as the same bug and break the cycle. A module that yields at top level makes every first `require` yield.
- **`script:GetActor()` is `nil` in a worker** -> it returns `nil` in a ModuleScript that isn't a descendant of the Actor (a shared module in `ReplicatedStorage`). Pass the Actor in. `require()` can't run in a desynchronized phase: require in serial first.
- **ReplicatedFirst loading script errors on `ReplicatedStorage.X`** -> it runs before the rest of the game loads; only `ReplicatedFirst` contents are safe without `WaitForChild`. Order: ReplicatedFirst scripts -> game loads, `game.Loaded` -> PlayerScripts and client Scripts in `ReplicatedStorage` -> character spawns -> character scripts.
- **Join handler misses players or runs out of order** -> players who joined before `PlayerAdded` was connected; two services each wiring `PlayerAdded` race. Wire the lifecycle once, call owners in order, loop `Players:GetPlayers()` (§1). Decide admission first (field case).
- **Boot dies quietly, no remotes, blank HUD** -> about 10 s of non-yielding boot hit `Script timeout: exhausted allowed execution time`; a `task.spawn` inside `Init` died with it (field case). Yield in long boot loops, `task.defer` optional warm-up.
- **Phone freezes ~5 s after joining live, fine in Studio** -> live clients often find everything already replicated, so no `WaitForChild` yields and the whole client start lands in one frame (field case). Repro with `task.wait(8)` at the top of the client bootstrap; pace starts per frame (`roblox-luau` §1).
- **Package copies never update in the live game** -> `AutoUpdate` applies **when a place is opened in Studio**; mass update **saves but doesn't publish**. Any edit marks a copy modified and disables its `AutoUpdate`; deleting or moving the `PackageLink` turns the copy into a plain object. Nested packages: only the top parent's `AutoUpdate` counts, and nested changes publish first.
- **Teleport lands in the wrong server or a reserved server never fills** -> routing fields conflict or legacy access codes (§2).

## What changed

| Change | Use now |
|---|---|
| `Player:LoadCharacter()` / `LoadCharacterWithHumanoidDescription` tagged Deprecated <!-- temporal: 2026-11 --> | `LoadCharacterAsync()` / `LoadCharacterWithHumanoidDescriptionAsync()`; both yield, call from the spawn owner after admission |
| `TeleportService:ReserveServerAsync()`, `TeleportOptions.ShouldReserveServer`, `ReservedServerAccessCode` deprecated <!-- temporal: 2026-11 --> | `TeleportOptions.ReservedServerId = HttpService:GenerateGUID(false)` |
| `CollectionService:CreateCollection(query, root?)` <!-- temporal: 2026-11 --> | live CSS-like query (`"Part.KillBrick"`, `[$Attr]`), root defaults to `Workspace`, callbacks per instance. **Keeps running after its variable goes out of scope**: call `:Destroy()` |
| Server Authority (`BindToSimulation`) <!-- temporal: 2026-11 --> | create instances inside the bound function; `Destroy()` and reparenting an instance already in the DataModel error there: flag with an attribute, destroy in a server `PostSimulation` connection. `Humanoid:EquipTool()`/`UnequipTools()` have no simulation access: weld a cloned `Model` instead |

## 1. One lifecycle owner

```luau
-- Illustrative: one entry point owns join/leave, in order.
local Players = game:GetService("Players")

local function wirePlayers(admit: (Player) -> boolean, owners: { { onJoin: (Player) -> (), onLeave: (Player) -> () } })
	local admitted: { [Player]: true } = {}
	local function join(player: Player)
		if admitted[player] or not admit(player) then return end
		admitted[player] = true
		for _, owner in owners do owner.onJoin(player) end
	end
	Players.PlayerAdded:Connect(join)
	Players.PlayerRemoving:Connect(function(player)
		if not admitted[player] then return end
		admitted[player] = nil
		for i = #owners, 1, -1 do owners[i].onLeave(player) end
	end)
	for _, player in Players:GetPlayers() do task.spawn(join, player) end
end
```

Admission first (field case): a joiner about to be bounced triggered first-session auto-start and pulled the host into a tutorial. When adding a gate (bots, practice, Studio-only), list every check it switches off: bot-fill checks once disabled bonus rounds in most servers (field case).

## 2. Places, servers and teleports

- `TeleportAsync(placeId, players, options?)` is server-only, at most 50 players per call; client `Teleport()` is deprecated. Once in a universe a client can reach any place unless **Access Control for Places** is "Secure within universe only" (`roblox-security`).
- `TeleportOptions` routing: set **one** of `ReservedServerId`, `VipServerId`, `ServerInstanceId` (or the deprecated pair); more than one errors. The first teleport with a new `ReservedServerId` creates the server, reusing it routes there: persist the GUID (DataStore, or MemoryStore for short matches).
- Keep a VIP party together across places: `VipServerId = game.PrivateServerId`. Inside: `game.PrivateServerId ~= ""` = reserved or VIP; `PrivateServerOwnerId == 0` = developer-reserved.
- `SetTeleportData` is client-visible: send an opaque ticket id, keep the authoritative record server-side (MemoryStore with TTL), claim it once on arrival, fail closed.
- `pcall` the call and also handle `TeleportService.TeleportInitFailed` (per player, so a group can half-arrive). `Flooded` = back off; `GameFull` = capacity; don't retry `Unauthorized`. Decide a straggler policy.
- Social slots (measured, two accounts): friends and players behind one public IP land together; `ServerInstanceId = host JobId` still moves a non-friend past reserved slots (closed JobId -> `GameEnded`). Publishing doesn't change the slot setting.
- Open DevForum reports (2026-10, private/VIP teleports): `TeleportAsyncResult.PrivateServerId` held an access code; a full VIP destination fell back to public; non-friends were routed to a public sub-place. Log where players actually land.


---
## Reference Module: `roblox-networking`

# Roblox Networking

## Scope

How data moves between client and server: remotes, replication, argument validation, hit and movement checks, prediction. Economy, purchases, admin and audits: `roblox-security`; ownership and Server Authority physics: `roblox-physics` §3; bandwidth measurement: `roblox-performance`.

"Field case" = measured in one of the owner's projects; tune on your game.

## Traps and review checklist (symptom -> cause -> fix)

- **Reward or claim repeats** -> a remote argument can be any type and format; a table keyed by whatever the client sent gives `2`, `"2"` and `"02"` separate entries. `typeof` check, whole-number check, look the value up in the server's own list and key by the server's id; compute eligibility from server state; mark it claimed only after the grant succeeds, or make claim + grant one idempotent write (`roblox-data` §4).
- **Table arrives mangled** -> mixed numeric + string keys break; non-string keys (Instance, userdata, function) become strings; a `nil` in any index truncates; metatables are stripped; functions arrive `nil`; tables are copies both ways. Send flat arrays or string-keyed dictionaries; validate every field, cap lengths and key counts.
- **Server sends an Instance, client gets `nil`** -> the receiver must already have it: not yet replicated, streamed out, or never sent. An instance created inside a `RemoteFunction` may not exist on the client when the call returns. Send an id, resolve it on arrival, handle late or absent. A path string has the same problem and authorizes nothing.
- **Client state change raced its remote** -> RemoteEvents on one connection are ordered (even across instances), but not relative to property and attribute replication, `RemoteFunction`s or `UnreliableRemoteEvent`s. Put related data on one channel or add a sequence number. Order is by handler **start**: a yielding handler lets the next message start first.
- **Unreliable messages vanish** -> dropped (never resent) when > 1000 bytes, when the client exceeds the throttle, when no listener is connected yet, or on congestion; they arrive out of order. Studio Output logs how many bytes over. Use only for replaceable data, with a sequence number; never for currency, inventory or damage.
- **Remote spam makes actions arrive late, not fail** -> a `RemoteEvent` over the throttle (§Limits) is delayed and kept in order, not dropped. Rate-limit in the handler so the server refuses early; reply to refusals.
- **Server thread hangs or errors on a client call** -> `InvokeClient` rethrows the client's error, throws if the client leaves, and yields forever if it never returns. Use a `RemoteEvent`. `InvokeServer` allows one call in flight per thread; across threads, responses can return out of order.
- **Every packet in a batch dropped, nil-index error inside a buffer library** -> a u8 string length wrapped past 255 bytes (401 became 145, field case). Use the long-string type for JSON and user text; assert sizes on the sender.
- **First-person client deleted its own character's parts on the server** -> changes a client makes to its own character can replicate, and so do animation tracks it plays there. Hide with `LocalTransparencyModifier`; never remove parts.
- **Timed reward exploited** -> `workspace:GetServerTimeNow()` is a smoothed shared clock (within 0.6% of local rate), and the docs call it not secure for timed rewards. Track durations server-side; a client timestamp is context, never proof: bound its age and match it to a server-known swing or shot id.
- **Server Authority place: input sent by remote** -> simulation input goes through `InputAction` and `RunService:BindToSimulation()` (needs `Workspace.UseFixedSimulation`); remotes still carry discrete requests. Replicated attributes must be among an instance's first 64, name ≤ 50 chars, string value ≤ 50 chars.

## Limits

| Item | Value <!-- temporal: 2026-11 --> |
|---|---|
| Client -> server rate | about 500 requests/s per client, shared by all remotes of the same type (RemoteEvent pool, Unreliable pool) |
| `UnreliableRemoteEvent` payload | 1000 bytes, larger is dropped (encoding and compression make pre-fire size hard to predict: test-fire) |
| No listener connected | `RemoteEvent`/`RemoteFunction`: queued until one connects; queue capped by count and memory, then `Remote event invocation discarded`. Unreliable: discarded at once |
| Server -> client | no documented rate cap; cost is bytes × recipients (`FireAllClients` multiplies by player count): measure it (`roblox-performance`) |
| Delivery scope | guarantees cover one connection in one direction; undelivered messages to a leaving client are lost |

## 1. Hit validation tolerances

Docs (client-server-boundary): check the shot origin is near the shooter's server position with latency slack, the hit point is near the claimed part's server position, and only **static** geometry blocks line of sight (dynamic blockers have moved). Also server-side ammo, fire rate, team, alive, and blocking states.

One working set (field case, tune your own):

| Check | Tolerance |
|---|---|
| Claimed eye vs head | 6 studs + lag allowance |
| Hit point vs target | 4 studs + target speed × 0.35 s, allowance capped at 60 studs |
| Range / cone | range + 3 studs; cone + 5° (25° melee) |
| Line of sight | colliding parts only; skip players and the target's body |
| Fire rate | token bucket at 1.15× weapon rate, burst 3 |

A ragdoll fix in another field case allowed up to 9 studs on non-standing targets. A failed tolerance check is a suspicion signal, not proof: count it, don't punish one packet. On characters that are combat targets, set accessories `CanQuery = false` so hats don't absorb headshots.

## 2. Client-triggered instances (official)

Validate their server events like remotes: enabled state, player alive and in range, server cooldown.

- `ProximityPrompt`: fires even with `Enabled = false` on the server; `Enabled`, `MaxActivationDistance`, `RequiresLineOfSight` and `HoldDuration` can be changed on the client. Only `Triggered` gets a server distance check; hold and `TriggerEnded` events have none.
- `ClickDetector`: no server checks at all; fires at any distance, disabled, or not on anything clickable.
- `DragDetector`: drag events check only `Enabled` and `PermissionPolicy`; clamp final positions server-side.

## 3. Prediction and timers (field cases)

- A timer on both sides drifts by the message delay: accept within about 0.1 s of the end (held to 80 ms jitter) and test from the timer's last frame.
- A melee server cooldown longer than the client's full swing (wind-up to recovery, miss path too) silently eats every other swing.
- Ack every predicted command, accepted or refused, with the authoritative state on refusal; an ack for N means older unacked commands were dropped. Wrap-aware compare for u16 sequence numbers.
- Predict cosmetics, not consequences: the shooter's own effect plays locally keyed by sequence (server-only effects took 190-290 ms even point blank); destruction, currency and score wait for the server.


---
## Reference Module: `roblox-security`

# Roblox Security

## Scope

What attackers exploit beyond one remote: duplication, economy, purchases, admin paths, place access, leaks, detection and bans, plus the pre-release audit. Validating a single remote (types, NaN, tables, rate, hit tolerances): `roblox-networking`; saves and cross-key moves: `roblox-data`; receipts: `roblox-monetization`; text filtering: `roblox-text`.

## Traps and review checklist (symptom -> cause -> fix)

- **Items duplicated after a trade** -> docs case: the player trades, leaves at once, and their save fails on invalid data; they rejoin with the old items while the partner keeps the new ones. Validate every party's data before committing, write a transfer record and apply each side idempotently (`roblox-data` §3), revert all on any failure.
- **Reward granted twice, or marked claimed and never granted** -> mark claimed only after the grant succeeds, or do both in one idempotent write keyed by an operation id (`roblox-data` §4).
- **Admin command used by a normal player** -> the caller is checked on the client, or by a remote argument ("isAdmin", a name). Check the caller's `UserId` or group rank on the server on every call, deny when the check errors, log every use with the caller and arguments.
- **Players reach locked, test or unreleased places** -> once in a universe a client can teleport to any place in it; turning off Direct Access only hides the Join button, and kicking after join is too late because replication starts first. Set Access Control for Places to **Secure within universe only** (server teleports only); keep dev and test places in a separate private universe; default-deny in join checks.
- **Unreleased content leaked** -> anything replicated can be dumped, and every LocalScript, client `RunContext` Script and replicated ModuleScript can be decompiled even if disabled or never required. A ModuleScript with server and client branches ships the server code. Keep server code in `ServerScriptService`/`ServerStorage`; don't publish content before it is live. Multi-place games: give the lobby its own Rojo project that maps only the modules it needs (one team's report).
- **Fling, speed or "Touched never fired"** -> an exploiter with network ownership (own character, nearby unanchored parts) can teleport, set any `WalkSpeed` without the server seeing a property change, write NaN/inf CFrames and velocities that fling others, and fire or suppress `Touched`. Anchor or server-own gameplay-critical parts; don't pay out from `Touched` on client-owned parts. Server Authority: `roblox-physics` §3.
- **Spam drains DataStore or server CPU** -> rate-limit every client-triggerable path (remotes, `Touched`, prompts, detectors), not only remotes, sized to backend limits (DataStore, BadgeService) and costly work such as cloning big models. Saves run on a server timer, never per request.
- **Legit players banned** -> one heuristic fired. Treat each as a signal: add to a suspicion score and act only on several different signals. Prefer silent logging, then quiet mitigation (rubber-band, clamp, drop), then restrictions, then bans; delay visible consequences; version detection rules and track consequence rates.
- **Probing exploiters go unseen** -> add a honeypot remote no client script fires, and track each remote's direction: a client firing a server->client remote is a near-certain signal.
- **Ranked mode open to tampered devices** -> gate on device trust (§2), but never treat a low level as proof of cheating.
- **Toolbox or player-authored scripts run with full rights** -> script sandboxing (beta): set `Workspace.SandboxedInstanceMode = Experimental` in Studio, else `Instance.Sandboxed` does nothing; grant `Instance.Capabilities` narrowly and avoid `AccessOutsideWrite`. <!-- temporal: 2026-09 -->
- **Store model "broke" with a capability error in Output** -> since 2026-05 Studio auto-sandboxes Creator Store inserts and blocks `require(id)`/`LoadAsset`, `loadstring`, `CapabilityControl` and `getfenv`/`setfenv` at runtime (a few grandfathered admin tools excepted). That is the backdoor pattern: replace the asset, don't lift the sandbox. <!-- temporal: 2026-05 -->

## 1. Ban API limits (official)

`Players:BanAsync`, `UnbanAsync`, `GetBanHistoryAsync`: server only, need `Players.BanningEnabled` (set in Studio, not scriptable), HTTP calls that can be throttled or fail: `pcall` them. Studio and team test don't ban production.

| Field | Rule |
|---|---|
| `DisplayReason` | max 400 chars, filtered, shown to the user |
| `ApplyDeviceBlock` | blocks the device 24 h; only `UnbanAsync` lifts it, not Creator Hub or Open Cloud |

## 2. Device trust and account signals (official)

<!-- temporal: 2026-11 -->

- `Player.DeviceTrustLevel`: `Pending`, `Unknown`, `None`, `Standard`, `Full`. Starts `Pending`, changes once, may stay `Pending` all session (treat as not trusted); always `Pending` in Studio; only the player's own client sees it, so read it on the server.
- Coverage: Android, Chromebook, Meta Quest supported; web browser `None`; iOS, macOS, Windows, Xbox, PlayStation `Unknown`. So most players are `Unknown`, which means "can't tell", not untrusted. Never compare levels numerically: use an explicit accepted set.
- `IntegrityService.EvaluatePlayerDeviceTrust`: server only, one per place (last assignment wins), runs after `PlayerAdded` with the level resolved, can yield while the player already plays, not called in Studio. Missing callback, error, nil or invalid return, or no return in time all mean the player stays.
- Gate ranked or trading on `{ Standard, Full }`, or route by level to a ranked place; keep casual play open.
- `Player:PromptAgeCheck()` and `Player.AgeChecked` (`Unchecked`/`Checked`, server-set): gate age-appropriate features on the server.

## 3. Pre-release audit

- **Authority:** every grant, price, damage and permission computed on the server from server data; each remote and prompt handler passes the `roblox-networking` checklist; client-relayed effects validated and rate-limited before `FireAllClients`.
- **Economy:** trades and gifts use transfer records; claims idempotent; purchases only via `ProcessReceipt`; heuristics on rate of gain.
- **Data:** session locking from a maintained library or the full protocol (`roblox-data`); persisted client values type- and size-checked.
- **Access:** Secure within universe only; no test places in the live universe; no secrets or server branches in replicated scripts.
- **Enforcement:** `BanningEnabled` on, rules and an appeal path published, detection logs with reason codes, no auto-ban from one signal.


---
## Reference Module: `roblox-data`

# Roblox Data

## Scope

DataStore, OrderedDataStore, MemoryStore and MessagingService work: saves, quotas, leaderboards, cross-server state. Open Cloud access from outside: `roblox-cloud`; Studio MCP access: `roblox-studio-mcp` §2; client trust: `roblox-security`; receipt idempotency: `roblox-monetization`.

## Traps and review checklist (symptom -> cause -> fix)

- **Coins doubled or a grant applied twice** -> `UpdateAsync` reruns the transform whenever another server wrote between its read and write, discarding earlier results. The transform can't yield and must be pure: no granting, remotes or counters outside it. Apply side effects after it returns.
- **Grant reported failed but the player got it anyway** -> a failed write call means no success response reached the server, not that nothing was written (error-codes doc). Before retrying or refunding, read back with `DataStoreGetOptions.UseCache = false`; key the grant by an operation id.
- **Studio playtest changed real player data** -> with "Enable Studio Access to API Services" on, Studio (and Studio MCP `execute_luau`) uses the **live** data stores; docs: enable it only on a separate test game. Suffix the store name under `RunService:IsStudio()` at least. MemoryStore is the opposite: Studio and production scopes are isolated.
- **Progress lost on shutdown** -> all `BindToClose` callbacks run in parallel and the server waits 30 s total. Save every player concurrently (`task.spawn` each, then wait), not in a serial loop; calls after teardown fail with 401/402.
- **`Request was added to queue` warning, then 301-306 errors** -> over the server or experience budget; each request queue holds 30, then requests drop. Gate bursts on `DataStoreService:GetRequestBudgetForRequestType`. `UpdateAsync` spends one read and one write.
- **`KeyThrottled` on one hot key** -> per-key throughput is 25 MB read / 4 MB write per minute across all servers, each request rounded up to 1 KB. Shard hot shared keys; batch counter increments.
- **Rollback to "10 minutes ago" impossible** -> a version is kept only for the first write per key per UTC hour; later writes that hour overwrite it. Superseded versions expire 30 days after being overwritten. Restore = `ListVersionsAsync` or `GetVersionAtTimeAsync`, then write that value (and its metadata) back as a new version.
- **"Deleted" data still readable** -> `RemoveAsync` writes a tombstone; old versions stay listable until they expire (matters for erasure). A data store marked for deletion keeps serving reads up to 24 h and writes for minutes; it can be restored for 30 days.
- **Write fails on a value that looks fine** -> invalid UTF-8 byte in a string, NaN/inf, an Instance or userdata, or JSON nesting deeper than 400 (`InvalidJson`). Validate before saving; one bad field fails the whole write.
- **Leaderboard missing history, or `MinValue must be an integer`** -> `OrderedDataStore` holds integers only, has no versioning or metadata (every write overwrites); `GetSortedAsync` pages hold 1-100 entries. `BatchGetAsync` works only on ordered stores and omits missing keys.
- **Global ordered board lags or drops writes** -> ordered writes per server default to only 30 + 5/player per minute. Batch increments per player, flush on a timer and on leave/close, keep failed writes for the next flush, cache top pages.
- **MemoryStore item gone or writes failing** -> it isn't durable: max expiry 45 days, and at the memory quota every write that grows usage fails (reads and deletes still work). Keep the source of truth in a DataStore; delete processed items.
- **Cross-server message missed or out of order** -> MessagingService is best effort, unordered, no replay; `PublishAsync` yields only until the backend has it. No ack is an unknown outcome: replay the same request id. Long-lived state goes in MemoryStore or a DataStore.
- **Server misses broadcasts at scale** -> receive caps are game-wide and shared by every topic (§1). Prefer pull from MemoryStore over push fan-out.
- **RTBF request can't be automated** -> deletion templates need the user ID as a static part of the store name, scope or key (`player_{UserId}`; `{UserId}` is case-sensitive). Hashed keys force manual erasure.

## 1. Limits

Per minute unless noted. Read live headroom with `GetRequestBudgetForRequestType` instead of hardcoding. <!-- temporal: 2026-11 -->

| DataStore item | Value |
|---|---|
| Experience budget (all servers + Open Cloud, shared) | read 300 + 40×CCU, write 300 + 20×CCU, list 300 + 2×CCU, remove 300 + 40×CCU; same for ordered |
| Per-server default (`SetRateLimitForRequestType` to change) | read 60 + 40×players, write 60 + 40×players, list 5 + 2×players, remove 60 + 40×players |
| Per-server ordered | read 60 + 40×players, **write and remove 30 + 5×players**, list 5 + 2×players |
| Metadata | key 50, value 250, all pairs 300 chars total |
| Per-key throughput | 25 MB read, 4 MB write, 1 KB minimum per request |
| Storage | 500 MB + 1 MB × lifetime users; compressed latest versions only, so don't pre-compress |
| Studio Run mode | separate static limits, possibly lower; test rate limits in Team Create |

| MemoryStore (game-level, shared by all servers) | Value |
|---|---|
| Request units | 1000 + 120×CCU; `GetRangeAsync`/`ReadAsync` 1 per returned item, `ReadAsync` +1 per 2 s waiting, hash-map `UpdateAsync` ≥2, `ListItemsAsync` partitions + items |
| Memory | 64 KB + 1.2 KB × users; quota drops 8 days after users leave |
| Per partition | throttling from about 30,000 units; one sorted map or queue = one partition; hash-map key about 5,000 write / 15,000 read units (`PartitionRequestsOverLimit`) |
| Item | value 32 KB, key 128 chars, expiry max and default 45 days |

| MessagingService | Value |
|---|---|
| Message / topic | 1 kB / 1-80 chars |
| Received per topic / whole game | 40 + 80×servers / 400 + 200×servers |
| Subscriptions per server / subscribe requests | 20 + 8×players / 240 per minute |

## 2. What changed

| Change | Use now |
|---|---|
| `InvalidJson` on nesting depth > 400 <!-- temporal: 2026-11 --> | flatten recursive trees before saving |
| `Player.User` (`Id`, `DomainType`, `DomainId`) <!-- temporal: 2026-09 --> | standard identity in new code; `Player.User.Id` equals `Player.UserId` (both return the effective ID: global for pre-rollout users, per-experience for post-rollout). Use `User:ToString()`/`fromString()` across domains. Scoped IDs not broadly rolled out yet <!-- temporal: 2026-11 --> |
| `game.ServerRestartScheduled(restartTime, source, attributes)` | earliest restart time: flush saves and stop new rounds before shutdown |
| PlayerList Friends/Global boards (beta) <!-- temporal: 2026-11 --> | read one OrderedDataStore registered in Creator Hub, one per experience; your server writes the scores |
| `Player:GetFriendsWhoPlayedAsync()` <!-- temporal: 2026-11 --> | custom friend boards: fetch only friends who played this experience (user IDs), not the whole friends list, to stay inside DataStore budgets |
| MemoryStore per-partition limits, Open Cloud `memory-store:flush` (`scope=LIVE` or `TEST`, clears every structure in it), Extended Services for paid quota <!-- temporal: 2026-10 --> | shard hot sorted maps and keys; flush only when the game can lose all of it |
| `OnUpdateAsync`, `RemoveVersionAsync` deprecated; scopes legacy | MessagingService; key prefixes (`ListKeysAsync(prefix)`) for new games |

## 3. Value across keys

There is no multi-key transaction. A trade or gift is two writes with a crash window between them: write a transfer record (operation id, both parties, amount, state) before the first write, make each step skip if already applied for that id, and sweep pending records on start-up, or document that a crash loses or duplicates value. Acknowledge (receipt, webhook, client "done") only after the write is durable.

## 4. Claim-once rewards (field case)

Offline earnings: compute during load in the same `UpdateAsync` that stamps last-seen, so a fast rejoin can't claim twice; cap the hours, ignore short absences (server hops), pay nothing before the first real save, and derive the rate from durable progress, not the last match. Serial-numbered items: take the serial from `UpdateAsync` on a per-item counter before writing the copy (a failure leaves a gap, never a repeat) and key each grant by an id stored in the save.


---
## Reference Module: `roblox-npc-ai`

# Roblox NPC & AI

## Scope

NPC, enemy or bot movement and upkeep: pathfinding, Humanoid walking, ownership, streaming, server cost of many NPCs. Physics ownership in depth: `roblox-physics` §3; profiling: `roblox-performance`; corpses and ragdolls: `roblox-physics` §2.

"Field case" = seen in one of the owner's projects; verify on your content.

## Traps and review checklist (symptom -> cause -> fix)

- **NPC stops partway on a long leg, `MoveToFinished` returns `false`** -> `Humanoid:MoveTo` times out after 8 s. Keep legs short (waypoints) or call `MoveTo` again on an interval to reset the timer. It also ends on ~1 stud arrival, a new `WalkToPoint`/`WalkToPart`, a `Humanoid:Move()` call, or a script setting the root's `CFrame`, so a teleport or knockback cancels the walk.
- **Path fails or hugs walls for a big or small NPC** -> agent defaults are for a standard character: `AgentRadius` 2, `AgentHeight` 5, `AgentCanJump` true, **`AgentCanClimb` false**, `WaypointSpacing` 4. Gaps lower than `AgentHeight` are unwalkable; a goal reachable only by jumping fails with `AgentCanJump = false`. Size per NPC type.
- **Path to a far target fails though one exists** -> start-to-finish straight-line distance over 3,000 studs fails, and a search can exhaust its 20,000-node budget well before that in open worlds or mazes. Waypoints with bottom Y outside ±65,536 are ignored. Route through intermediate goals.
- **NPC re-paths constantly while fleeing** -> `Path.Blocked` also fires for waypoints **behind** the agent. Recompute only when `blockedWaypointIdx >= nextWaypointIndex`, with a bounded retry; never call the follow function recursively from `Blocked`. `Path.Unblocked` exists for the reverse.
- **Path wades through water or lava** -> default search is shortest (it only tries to avoid jumps). `Costs` keys are `Enum.Material` names as strings or `PathfindingModifier.Label`s; `math.huge` = impassable, a high finite cost (100, 1,000) = last resort.
- **Region cost or `PassThrough` door has no effect** -> the modifier's part must be `Anchored` with `CanCollide = false` and its `Label` must match a `Costs` key. `PassThrough` makes the path go through the door; the NPC still has to open it.
- **Boat, zipline or teleporter never used** -> `PathfindingLink` (`Attachment0` -> `Attachment1`, `Label`) needs a `Costs` entry for its `Label` cheaper than the alternative (`UseBoat = 2` vs `Water = 20`), and your follower must act on the waypoint's `Label` (custom action) instead of walking it. Climb waypoints carry `Label == "Climb"`.
- **Client script can't find the NPC or its parts arrive piecemeal** -> under streaming, server NPCs exist on a client only near its focus. Set NPC models `ModelStreamingMode = Atomic` for client visuals; client pathfinding sees only streamed-in geometry, so target parts in `Persistent` models after `Workspace.PersistentLoaded`, and expect streaming to block or unblock paths mid-walk. Server pathfinding sees the whole world.
- **Path cost spikes when doors or platforms move** -> moving collidable geometry makes the navigation mesh rebuild. Keep moving blockers `CanCollide = false` where gameplay allows, and capture a MicroProfiler trace before blaming the AI loop.
- **Bot reads as "a bot"** -> slow walk speed: 8.5 studs/s was obvious, 11 felt right (field case). Tune reaction delay, aim error and cooldowns instead, with the players' movement numbers.
- **Server lags with many NPCs** -> every live NPC is a server-simulated, replicated Humanoid. Think less often, stagger work, and for crowds keep NPCs virtual (§1); measure at the target count.

## Limits

| Item | Value |
|---|---|
| Path request | <= 3,000 studs straight line; 20,000-node budget; waypoints within Y ±65,536 |
| 10 active ragdoll NPCs + corpses, one client owner | 0.25 ms physics + 0.6 ms heartbeat per frame (field-measured) |
| 40 virtual NPCs drawn as client anchored rigs | ~0.2 ms client script per frame (field-measured) |
| Think-rate start point | 0.1 s within ~90 studs, 1 s past ~220 studs; reaction delay 0.15-0.28 s; then profile (field) |

## 1. Many NPCs

- **Virtual server, client rigs:** keep position, state and decisions as data on the server (replicated about 20 Hz), and draw each NPC on clients as an anchored rig moved with `workspace:BulkMoveTo` plus default animations. Switch to shared server physics only for bodies and severed pieces; damage stays server-authoritative, gore client-only, collision groups let players walk through piles (field case).
- **Sense / think / act:** stagger each bot's raycasts on its own phase; keep decisions in a pure function with no Roblox calls so Lune tests and seeded headless runs can check it; act with player movement numbers.
- **Measure progress, not state labels:** log bots that wanted to move 5 of 10 s but moved under 3 studs (with seed and position). Give fixed objectives a no-progress timeout and temporary rejection; moving chase targets need their own replan rule. Claim scarce objectives (cover, items) so a group doesn't converge on one.
- **Server Authority:** with `Workspace.AuthorityMode = Server`, ownership is not the authority model; NPC logic stays on the server either way (`roblox-networking`).


---
## Reference Module: `roblox-physics`

# Roblox Physics

## Scope

Ragdolls, corpses, knockback, network ownership, hit queries and physics cost. Server Authority: `roblox-networking`.

"Field-measured" = measured in one of the owner's projects; verify on your content.

## Traps (symptom -> cause -> fix)

- Code finds no `Motor6D` -> new R15 rigs (2026) have none: 15 `AnimationConstraint` + 14 enabled `BallSocketConstraint`. Never write `C0`/`C1` (§1).
- Ragdoll shakes -> sockets added on top of the built-in ones. Remove them.
- Ragdoll stays stiff -> `IsKinematic = false` alone holds the pose; also set `AngularStrength = 0` (or `Enabled = false`) (Studio 2026-11).
- Pelvis twitches while limp -> the animated **Root** joint (HRP→LowerTorso) still drives it. Weld HRP-LowerTorso during ragdoll; restore Root on get-up (§2).
- Corpse limbs sink -> R15 limbs default `CanCollide = false` and a live Humanoid keeps forcing it. Limbs `CanCollide = true`, destroy Humanoid and HRP.
- Kill knockback tiny -> pushed on the death frame. Apply one physics step later, once, on `AssemblyRootPart`.
- Bot deaths fling randomly -> bots are server-owned, players client-owned. Check owner, impulse once on root scaled by `AssemblyMass`, Humanoid state (§2).
- Players can't push bodies -> clients can't push server-owned parts. Hitter ownership: ~67 ms vs ~200 ms reaction at 120 ms ping; mid-flight handoff is a small pop (§3).
- Impulse works once / body doesn't move -> apply on the owner, on `AssemblyRootPart` (a massless welded part desynced), reset leftover velocity (§3).
- Shots pass through / melee hits invisible boxes -> `CanQuery = false` works **only when `CanCollide = false`** (docs); rays hit `CanCollide = false` parts unless `RespectCanCollide = true`. Then filters, `CollisionGroup` (§4).
- Placement refused, "tool does nothing" -> Include list misses the real colliders; server never told the client why (§4).
- Physics ms high -> contacts: a free part holds far more than it touches; Motor6D/bones don't help. Read `Stats.ContactsCount` delta, collision groups, anchor at rest, `BulkMoveTo` (§5).
- Head won't fragment -> `GeometryService:FragmentAsync` fails on the stock head mesh. 240 fragments froze ~221 ms, ~60 was fine (field-measured).

## Limits (field-measured)

| Case | Cost |
|---|---|
| Free part in a dense map of small parts | ~300 contacts while touching ~2 |
| ~100 free debris pieces | 30k contacts, 30-45 ms physics |
| Collision group: debris ignores tiny map parts | 239 -> 41 contacts per piece |
| 1,750-part fallen piece at rest, unanchored vs anchored | 17 ms vs 6 ms per step |
| 5.5k physics parts vs 5k anchored via `BulkMoveTo` | 60-70 ms vs 6-11 ms |
| Waking a large settled body for an unrelated hit | ~41 ms physics for seconds |
| Client simulation range | parts ~1,400 studs away didn't simulate |

## 1. Character rigs: AnimationConstraint (2026-11)

With `StarterPlayer.AvatarJointUpgrade` on (default for new experiences; a Studio setting, not script-writable), R15 characters spawn with `AnimationConstraint` joints. Default R15 in Studio, November 2026: 15 `AnimationConstraint`, 14 enabled `BallSocketConstraint`, 4 `RigidConstraint`, no `Motor6D`. <!-- temporal: 2026-11 -->

| Motor6D habit | On an AnimationConstraint rig |
|---|---|
| `FindFirstChildOfClass("Motor6D")`, `IsA("Motor6D")` | Finds nothing. Accept `AnimationConstraint`, fall back to `Motor6D` for legacy/custom rigs |
| Write `C0`/`C1`/`Part0`/`Part1` | Read-only aliases of the attachments. Don't edit `RigAttachment.CFrame` either (breaks retargeting) |
| `neck.C0 = base * rot` per frame | `joint.Transform = rot * joint.Transform` in `RunService.PreSimulation` (the `Animator` overwrites `Transform` before that); skip frames where `Animator.EvaluationThrottled` |

`IsKinematic = false` makes a joint chase `Transform` with force: `LinearStrength`/`AngularStrength` are normalized frequency (`f / 60`; `0` = no force; well above `1` goes unstable), `*Damping` `1` = critical.

## 2. Ragdolls, corpses, death launches

Limp test (Studio 2026-11, default R15, mean joint deviation after 4 s): `IsKinematic = true` 0.0°; `IsKinematic = false` with defaults (`AngularStrength = 1`) 2.1°, holds pose; plus `AngularStrength = 0` 44.5°, limp; `Enabled = false` 44.3°. Hand-built sockets doubled 14 to 28 and shook: list the rig's constraints by class first.

- Recover by restoring recorded values (don't rebuild joints), then `GettingUp`, then return ownership. Stacked stun/ragdoll effects need one recovery owner, or the second snapshots modified joints as "original".

Pelvis twitch (field-measured): the cause is the Root joint, not the waist joint or torso collisions. Disable Root and hold HRP to LowerTorso with a `WeldConstraint` for the ragdoll; on get-up destroy the weld and re-enable Root.

Corpses:
- Keep any root collision box no wider than the body.
- Settle: anchor once every part moved under ~0.25 studs and 5° for 0.3 s, never in the air; wake on a hit; cap the count, fade oldest first.
- Client-simulated death copies must drop rig attachments or their Humanoid rebuilds joints.
- `FragmentAsync` worked on R15 torso and limbs; for heads use a custom mesh or pre-made pieces.

Kill knockback (field-measured): death-frame pushes moved bodies ~3 studs while survivors flew; apply after the next `PostSimulation`/`Heartbeat`. A disabled `Dead` state prevents `Humanoid.Died`; keep bot-only corpse workarounds off real players.

## 3. Ownership, velocity, assemblies

- Responsive hits on shared bodies: give ownership to the hitter with hysteresis (last hitter for a few seconds, else nearest player in a radius); damage stays on the server.
- Anchoring a character root to freeze it gives infinite assembly mass: mass-scaled forces become infinite and position goes NaN on unanchor. Freeze with zero walk/jump.
- Player-owned physics is not a security boundary. Server Authority (`Workspace.AuthorityMode = Server`) keeps core objects server-owned with prediction; `SetNetworkOwner()` is not a substitute. Continuous input goes through `RunService:BindToSimulation()` (needs `Workspace.UseFixedSimulation`); make hit transitions idempotent across resimulation. Movers and `BodyMover`s may need rework ([DevForum 2026-07](https://devforum.roblox.com/t/full-release-ship-fair-and-competitive-games-with-server-authority/4727993/5)). Details: `roblox-networking`.

Field-measured:
- Judge a launch by `AssemblyCenterOfMass`/`AssemblyLinearVelocity`, not one part (a tipping plate raised a corner 88 studs at zero velocity).
- Overlapping client copies launched up to 330 studs/s despite `NoCollisionConstraint`s; cap rise, speed and spin in `Heartbeat`.
- Dash momentum dies when `LinearVelocity` is disabled (the Humanoid zeroes sideways speed): keep it on, aimed at current velocity minus `Gravity * dt` on Y.
- `IKControl` on arms flipped 120-180° per frame when a hand crossed the chest or went overhead. Use analytic two-bone IK into `Transform` in `PreSimulation`, elbow bent toward a fixed pole.

## 4. Raycasts and spatial queries

- Invisible colliding boxes caught every close melee ray despite `CanQuery = false`. Visual MeshPart floor (CanCollide off) over an invisible collider: decide `RespectCanCollide` deliberately.
- `ExcludeInstances`/`IncludeInstances` combine; exclusion wins. `IncludeInstances = nil` = everything, `{}` = nothing. Legacy `FilterDescendantsInstances` + `FilterType` still works.
- Include only hits descendants of the listed instances: colliders outside the arena folder made placement rays miss real floors. Send the player a visible refusal reason.
- New (2026-11): `RaycastParams.Margin` (>= 0) expands the cast shape, so non-zero on `Raycast` is a sphere cast (counts toward the size limit). `RaycastParams.SizeGradient` (>= -1) scales the shape over the cast (`1` ends twice as large), for cone melee sweeps. `WorldRoot:Shapecast(part, dir, params?, cframeOverride?, sizeOverride?)` casts a part's geometry from another pose without moving it; it ignores parts initially intersecting (use `GetPartsInPart`), max 1024 studs, throws on Terrain. <!-- temporal: 2026-11 -->

## 5. Contacts and debris

- Cost is contacts, not which machine simulates. Cheap debris = anchored, non-colliding parts moved by your own sim with one `workspace:BulkMoveTo` per frame and raycasts for landing, or one invisible physics proxy per chunk carrying anchored visuals.
- `Stats.ContactsCount` is scene-wide: price an object by reading it before and after adding it. `GetTouchingParts` won't show the hidden contacts.
- Anchor big resting debris after ~1 s still; client piles below ~0.5 studs/s and 0.3 rad/s held 0.5 s. Settle loot only when slow ~0.15 s and grounded (lowest point within ~0.25 studs of a down-ray hit); first-slow-frame anchoring caught 9 of 22 mid-bounce. Wake settled bodies only for events that can remove their support.
- `BasePart:BindToCollisionSummaries` (2026-10): per-frame callback after simulation with `Point`, `Normal`, `RelativeVelocity`, `Area`, `Part1` per contact patch. Nothing for sleeping-on-sleeping or `CanCollide = false`. **Nothing replicates**: subscribe on the owner (the server read ~5 for a 19 studs/s client throw). Impact speed = `math.abs(s.RelativeVelocity:Dot(s.Normal))`. Validate damage on the server. <!-- temporal: 2026-11 -->
- `Enum.CollisionFidelity.Tunable` (2026-10) exposes `CollisionPrecision` (0-1, set in Studio, not by game scripts; default from mesh size). Cheaper: `Box`, `Hull`. <!-- temporal: 2026-11 -->
- A November 2026 wedge collision fix also changed block collisions and broke obby techniques ([thread](https://devforum.roblox.com/t/wedge-collision-fix-alters-block-parts-and-other-non-wedge-collisions-breaking-high-level-obbies/4997906/1)): re-test collision shapes after engine updates.


---
## Reference Module: `roblox-camera`

# Roblox Camera

## Scope

The default camera's behaviour and custom replacements: occlusion, screen-to-world rays, zoom and mouse-lock settings, first person, shake and recoil, cutscenes, spectate. Input binds: `roblox-input`; screen insets and safe areas: `roblox-ui` §1.

"Field case" = seen in one of the owner's projects; verify on your content.

## Traps and review checklist (symptom -> cause -> fix)

- **Camera clips through walls after a map rebuild (meshes + invisible collision boxes)** -> the default camera only pulls in for parts that are `CanCollide = true` and mostly opaque. Visual meshes with `CanCollide = false` are ignored, and so are invisible proxies: `Camera:GetLargestCutoffDistance` (which PopperCam uses) skips `CanCollide = false`, `Transparency > 0.95` and water; the PlayerModule's Popper source was seen skipping total transparency >= 0.25, counting `LocalTransparencyModifier` (check the current source). Make collidable, visible geometry stand where the walls are (§1).
- **"Fixed" occlusion still clips in Play** -> property checks aren't proof. Verify against the real geometry: cast the camera's rays against the old and new map at the same sample points and compare hit distances, then back the camera into walls at known spots (§1).
- **Hiding spot, locker or vehicle shell shoves the camera in** -> ghost it locally with `LocalTransparencyModifier` past the threshold above instead of turning off collision. `DevCameraOcclusionMode` (`Zoom` default, `Invisicam`) is set on `StarterPlayer` and can't be changed per player.
- **Aim ray off by the top bar** -> mixed coordinate spaces. `UserInputService:GetMouseLocation()` ignores the inset -> `ViewportPointToRay`; `InputObject.Position` (mouse/touch) and `ScreenPointToRay`/`WorldToScreenPoint` include the inset. Both rays are unit length: scale `Direction` before `Raycast`.
- **Shift lock, camera mode or movement mode won't change from a LocalScript** -> `DevEnableMouseLock`, `DevComputerCameraMode`, `DevComputerMovementMode` are server-set only (defaults from `StarterPlayer`); the player can still turn the mouse-lock switch off in settings, so never make shift lock the only way to aim. `CameraMaxZoomDistance` below `CameraMinZoomDistance` is raised to the minimum; equal values lock zoom.
- **Orthographic view works in Studio, not live** -> `Camera.ProjectionType = Orthographic` (`OrthographicSize`, `OrthographicMode`) is a Studio beta; published games can't use it yet <!-- temporal: 2026-11 -->. Screen rays are parallel there; recheck world-to-screen maths.
- **View drifts after recoil, head bob or rotational shake** -> the default camera reads its own CFrame back as input: ±4° kicks re-based on it drifted 1.7°-17.8° pitch and 2.7°-17.7° yaw over a few runs; translation-only shake drifted 0° (field-measured). Remove the kick before the camera step and re-apply after (§2).
- **Cutscene or test camera snaps back after setting `Scriptable`** -> the game's own camera controller keeps writing `CFrame`. Bind the override at `RenderPriority.Last`, disable the project's first-person/viewmodel controllers for the shot, confirm the CFrame held next frame (field case).
- **Fast subject (launch, vehicle, ragdoll) trails or shakes** -> an exponential follow lags by about `speed / rate` (~6 studs at 80 studs/s, rate 14). Lead the follow point by `AssemblyLinearVelocity * dt`, then lerp (average error ~0.3 studs, worst 0.95, field-measured); follow an anchored proxy moved at `Camera.Value - 1`, not the tumbling Head.
- **Zoom lands short after a tweened pull-in** -> hold the final `CameraMin/MaxZoomDistance` through at least one native camera update before reopening free zoom (~0.2 studs lost per cycle otherwise); compare stored zoom with ~0.1-stud tolerance (field-measured).
- **Spare cameras vanish / ViewportFrame rays wrong** -> setting `Workspace.CurrentCamera` destroys other `Camera`s directly under `Workspace` (keep them in a Folder or Model). Only `CurrentCamera` updates `ViewportSize`; `ScreenPointToRay` works only for it. Use `ViewportCamera` for `ViewportFrame.CurrentCamera`: it replicates and works in Team Create.
- **Collision-safe offset still clips at corners** -> `Spherecast`/`Blockcast` don't detect parts the shape starts inside. Handle start overlaps separately, let clearance override the preferred minimum distance, and test corners, shelves and low ceilings.
- **Death cam or spectate leaves the wrong subject or locked controls after respawn** -> restore to the current character and controller, not a snapshot taken before a respawn or newer camera mode; release on timeout, subject removal and round change. `CameraSubject = nil` reverts to the previous subject.

## What changed

| Change | Use now |
|---|---|
| `CFrame.new(pos, lookAt)` replaced | `CFrame.lookAt(at, target, up?)`; near straight up/down pass your own `up` or use `CFrame.fromMatrix` (the default up flips to the X axis) |
| `Player:GetCameraState()` (Server Authority) <!-- temporal: 2026-11 --> | server reads any player's `CFrame`/`FieldOfView`/`ViewportSize` for aim validation; CFrame comes via the input stream, FOV/size via property replication, so they can disagree; still player data (`roblox-security`) |
| Free camera | Left Shift + P for owners/editors in playtests and live; its menu needs `Workspace.PlayerScriptsUseInputActionSystem`. Debug and footage only, not a spectator mode |

## 1. Occlusion fix and verification (m-0083 shape)

- Verify in Play on both maps: from the character's head, `Camera:GetLargestCutoffDistance({character})` at sampled camera positions, or `workspace:Raycast(focus, cameraPos - focus, params)` (exclude the character) along walls, roofs and doorways. Every sample that hit on the old map must hit at about the same distance on the new one. Then walk the camera into a few walls on PC, phone and gamepad.

## 2. Rotational kick without drift

```luau
-- Illustrative: kick never leaks into the default camera's aim.
local CAM = Enum.RenderPriority.Camera.Value
local kick, applied = CFrame.identity, nil -- recoil code writes `kick`
RunService:BindToRenderStep("KickRemove", CAM - 2, function()
	if applied then camera.CFrame *= applied:Inverse(); applied = nil end
end)
RunService:BindToRenderStep("KickApply", CAM + 3, function()
	if kick ~= CFrame.identity then camera.CFrame *= kick; applied = kick end
end)
```

Several kickers nest last-on-first-off (B applied at `+4` comes off at `-3`, before A at `-2`). Verify by recording pitch and yaw before a burst and after it settles, over several bursts: they must return exactly.


---
## Reference Module: `roblox-input`

# Roblox Input

## Scope

Touch, gamepad, keyboard/mouse and TV-remote input: binds, on-screen action buttons, cancel paths, button hints. Layout, safe areas, touch-button placement from `TouchGui` and gamepad focus graphs: `roblox-ui` (§1, §2); aim and shoulder cameras: `roblox-camera`; sending input to the server: `roblox-networking`.

"Field case" = seen in one of the owner's projects; verify on your content.

## Traps and review checklist (symptom -> cause -> fix)

- **Key bind does nothing or opens a Roblox panel** -> it collides with a default bind. Always reserved: Esc/`ButtonStart` (Roblox menu), F9, F11, F12, PrintScreen. Reserved unless you disable the feature: `/` chat, **Tab player list** (`CoreGuiType.PlayerList`), **backquote backpack**, 0-9 tool equip, Backspace drop tool, `\` UI selection, Shift mouse lock (`EnableMouseLockOption`); gamepad `ButtonL1`/`ButtonR1` swap tools, `ButtonR2` uses the tool, `ButtonSelect` UI selection. Never put a core feature on backquote (missing on many layouts), and every keyboard-opened panel also needs a tap button for touch (field case) (§1).
- **Interactive `SurfaceGui` buttons ignore clicks** -> the `SurfaceGui` must live under `PlayerGui` (`Adornee` = the part), **and the adorned part needs `CanQuery = true`**, or input never reaches the button. Mounting it right is not enough if the sign part is `CanQuery = false`.
- **Cursor trapped in a menu in first person / shift-lock** -> a visible `GuiButton` with `Modal = true` overrides `MouseBehavior` (unless right mouse is held), but the icon can stay hidden and per-frame camera code re-locks it. Set `MouseIconEnabled = true` too, drive both from one "any menu open" state that the camera code also reads (per-screen mouse code left invisible cursors and locked cameras, field case, repeated), restore on close, and close with a key and gamepad B (§1).
- **Clicks dropped near a proximity prompt in a locked-mouse game** -> `ClickablePrompt = true` (default) puts the prompt button under the centred cursor; it sinks `MouseButton1` (`gameProcessedEvent = true`) and drops held actions (field case). Set `ClickablePrompt = false` when the prompt is created (in `PromptShown` was too late); tap still works on mobile per the docs.
- **Touch buttons show on a PC, or stay after plugging in a pad** -> layout picked once from `TouchEnabled`. Show controls from `UserInputService.PreferredInput` and re-run on `GetPropertyChangedSignal("PreferredInput")`. `GetLastInputType()` flips on every input and reports `Focus` on window focus; don't drive layout from it.
- **TV remote not detected** -> `Enum.PreferredInput.MicroGamepad` exists but is **not set yet** for these devices <!-- temporal: 2026-11 -->. Check `Gamepad1` connected and `GamepadSupports` false for both `Thumbstick1` and `Thumbstick2` (`ButtonCenter` too for a TV remote). Never detect by keycode: centre arrives as `ButtonA`, back as `ButtonB`, arrows as D-pad in menus but `Thumbstick1`/`Thumbstick2` in gameplay, same as a full pad.
- **Controller stuck in a menu** -> the gamepad button that opened the menu is still bound and swallows navigation. Menu binds must `Pass` (or their context be disabled) while any window is open; the D-pad that opened a window can't close it (it moves focus there), so close with B. Third-party top-bar libraries may listen on raw `InputBegan` for D-pad Up. Focus graph: `roblox-ui` §2.
- **Attack fires under a menu, or jump dead after closing one on gamepad** -> gate every gameplay handler on one check: `gameProcessedEvent`, `GetFocusedTextBox() == nil`, `not GuiService.MenuIsOpen`, `GuiService.SelectedObject == nil`, no game window open. CAS handlers get no `gameProcessedEvent`.
- **Charged throw fires when the player cancelled** -> cancel is not release. Cancel (never complete) on `UserInputState.Cancel`, window open, unequip/death, `WindowFocusReleased`, a `PreferredInput` change, or `GamepadDisconnected` of the pad that started the hold (poll that pad, not `Gamepad1`). CAS delivers `End`/`Cancel` (and touch-button input) with `KeyCode.Unknown`: branch on state before any keycode filter.
- **Gamepad R2 stopped firing the tool** -> `Tool.ManualActivationOnly = true` also kills the `BindActivate` route the default controls use for `ButtonR2`. Set it from `PreferredInput`, not `TouchEnabled`.
- **Gamepad/touch shots go to a stale point** -> aim code reads `GetMouseLocation()`. With `PreferredInput` not `KeyboardAndMouse` or the mouse locked, aim from the viewport centre and show the reticle (`roblox-camera`).
- **Wrong glyph or "Press 1" on console** -> hardcoded key names. Use `GetStringForKeyCode(key, Enum.KeyCodeStringFormat.Abbreviated)` / `GetImageForKeyCode(key)` (separate PlayStation and Xbox image sets; Studio emulation returned PlayStation in a field case) or `InputActionLabel`; refresh on `PreferredInput` change, including tooltips and tutorial text. Hotbar cycles on `ButtonL1`/`ButtonR1`, not number hints.
- **Feels like auto-fire** -> presses refused during cooldown are queued. Act only on a press that arrives when ready; clear the queued flag on every refused press.
- **Gadget runs forever after equip** -> hold-to-run is a toggle on touch/gamepad (correct: the thumb also steers) but a trigger already down at equip lands its release in the toggle path. Clear the held flag on equip and unequip.
- **Move vector reads nothing** -> `Workspace.PlayerScriptsUseInputActionSystem` (Studio property) makes the default controls run through input actions; code requiring `PlayerScripts.PlayerModule` for the move vector gets nothing. Read the movement `InputAction`.

## What changed

| Change | Use now |
|---|---|
| `ContextActionService:BindAction` and related binds "planned for deprecation" <!-- temporal: 2026-11 --> | Input Action System: `InputContext` > `InputAction` > `InputBinding` instances (key, pad, `UIButton`). Keep old CAS code, migrate on touch |
| `InputAction:Fire()` deprecated | `InputBinding:Fire(state)` on a binding with `Type = Scriptable`; silently ignored if the action or its context is disabled; errors on a type mismatch |
| `PreferredInput` (`KeyboardAndMouse`, `Gamepad`, `Touch`, `MicroGamepad`) | Present controls from it; `InputAction.PreferredBinding` gives the matching binding |
| `InputActionLabel`, Input Action Manager (Window > Input): beta <!-- temporal: 2026-11 --> | Label shows the live key/icon for an action; Manager flags missing (yellow) and duplicate (red) bindings |
| Server Authority | Simulation input through the IAS, processed in `RunService:BindToSimulation()` (needs `Workspace.UseFixedSimulation`), not a `RemoteEvent` stream |

## 1. Menus and keys

- Every clickable popup needs a key on PC: with the cursor locked centre, a mid-game vote can't be clicked. Route popups through a key players know; phones tap.
- Bag/inventory on PC: pick a key outside the reserved list above (for example `B`, `I`), or disable the player list / backpack (`StarterGui:SetCoreGuiEnabled`) before taking Tab or backquote.
- Menu blocking in the IAS: enable a higher-`Priority` `InputContext` with `Sink` that binds the gameplay keys while the menu is open; raw `UserInputService` handlers still need the gate above.

## 2. Testing

Built-in Studio MCP: `user_keyboard_input`, `user_mouse_input`, `character_navigation` and the `rbx-device-simulator-lua` skill (`roblox-studio-mcp`). Per feature: controller-only cold join; tap, hold, release and cancel (open a window, the Roblox menu, unplug the pad mid-hold: nothing fires); drag the camera across every touch button; switch touch -> gamepad -> mouse without respawning; Xbox, PlayStation and TV Remote in Controller Emulator. The simulator doesn't reproduce console system overlays or thumb reach: test those on hardware.


---
## Reference Module: `roblox-map`

# Roblox maps, headless

> **First time on this machine?** Read `LOCAL.md` in this folder. If it does not exist, run the
> `roblox-skills-setup` skill (or copy `LOCAL.template.md` to `LOCAL.md` and fill it in).
> `LOCAL.md` holds your paths and tool locations; it is yours and is never shared.

A map is not a pile of parts. It is a **playable volume**, and the only
questions worth automating about it have right answers: can you get there, can
you get back, can you see across it, how long do you fall.

```
map.json
  -> resolve to ONE tree
       |-> plan.png     annotated top-down + elevation, drawn from the tree
       |-> prove        P checks (parts) + T checks (terrain), from raycasts and the movement profile
       |-> terrain/     heightfield, material map, preview (terrain maps)
       |-> build.lua    execute_luau, small maps
       |-> map.rbxmx    Insert from File, large maps
       |-> serve_map    HTTP payload for scripts/luau/build.lua (parts, meshes, terrain, tide)
  -> Studio -> verify the PLACE -> playtest the spawn -> look
```

The plan, the report and every builder come from the same resolved tree. The
preview cannot disagree with what ships.

**Scope.** This skill makes and proves the layout: greybox parts, terrain,
spawns, boundaries, lighting presets. It does not make props, buildings, trees
or textures. Place your own models in the spec as parts that carry a `mesh`
name (see "Meshes: placing your own"), or generate them with the separate
`roblox-3d-model` skill. Greybox is the stage the prover is for: prove the
layout first, then dress it.

Needs Python 3 with `numpy`, `scipy` and `Pillow`. The Studio steps use the
Roblox Studio MCP (`execute_luau`).

---

## Quick start

```bash
python scripts/prove.py minimal                         # START HERE: the smallest valid spec, copy it for your own
python scripts/prove.py sky_citadel                     # check a spec: under a second, no Studio
python scripts/plan.py  sky_citadel --prove -o plan.png # look at it
python scripts/build_map.py meadow_island               # prove + plan + terrain, into work/MeadowIsland/
python scripts/build_map.py sky_citadel --serve         # ...then serve it to Studio and print the bootstrap
python scripts/emit.py  duel_arena --lua build.lua      # small map, paste into execute_luau
python scripts/emit.py  duel_arena --rbxmx Arena.rbxmx  # large map, Insert from File
python scripts/verify_map.py                            # self-test: sabotage a map, the prover must catch it
python scripts/checks_terrain.py --selftest             # self-test the terrain checks
```

A spec is found by path, or by name in `specs/`. The shipped specs:

| Spec | What it shows |
|---|---|
| `specs/minimal.json` | the smallest valid spec: two decks and a jumpable gap. WARNs only on P11 (empty space), which is expected for a test map. Copy this to start |
| `specs/sky_citadel.json` | a greybox sky arena: floating islands, a raised plaza, stair bridges, towers. PASSes |
| `specs/meadow_island.json` | a TERRAIN map: island, beaches, terraces, mesa, a graded road to a flattened pad, a swim-only islet. WARNs on T8 (no cliff panels on the steep rim, since this free version ships no dressing) |
| `specs/duel_arena.json` | a wall-running knockback arena on a custom movement profile. FAILs P9 on purpose (read its FIX line); it is the `verify_map.py` baseline |

`prove.py` exits 0 on PASS and 1 on WARN or FAIL, so read the RESULT line, not
the exit code. Prove first. It runs in under a second with no Studio, so there is no reason to
build a map you have not checked.

---

## The one thing to understand first

**Do not use PathfindingService to decide whether a map is walkable.**

Measured against a live Studio edit session:

| Probe | Result |
|---|---|
| 1.5-stud step | `Success`, 39 waypoints |
| 3.0-stud step | `Success`, 39 waypoints |
| **12-stud unclimbable wall** | **`Success`, 39 waypoints** |
| empty void, nothing to stand on | `NoPath` |
| solid wall across the route | `NoPath` |
| **wide-open doorway** | **`NoPath`** |

The edit-mode navmesh lags geometry edits by more than two seconds and does not
reliably rebuild, so it will tell you a wall is walkable and a corridor is not.
A confident pass on an unclimbable wall is precisely the failure this skill
exists to prevent. Reachability is therefore computed here from raycasts and the
movement profile. Raycasting in edit mode is exact and was verified the same
session (`HIT Ground y=0.00`).

---

## The spec

Geometry plus **intent**. Intent is what makes the prover possible: without it
the only question available is "is this map good", which has no answer.

```json
{
  "name": "DuelArena",
  "profile": "wallrun_example",
  "ground_is_parts": "a floating sky arena: the deck IS the movement design",
  "volume": { "bounds": [[-110,-40,-110],[110,80,110]],
              "killPlane": -40, "ringOutOffset": 10, "lift": 8 },
  "parts": [
    { "id": "Deck", "size": [140,12,140], "pos": [0,-6,0],
      "roles": ["arena_floor","wallride","ringout_edge"] },
    { "id": "Ramp", "size": [20,26,40], "pos": [0,13,-40], "ramp": "+z",
      "roles": ["core_access"], "grounded": true },
    { "id": "Ledge", "size": [26,3,14], "pos": [78,-15.5,0], "ring": 4,
      "roles": ["crouch_anchor","pocket"] }
  ],
  "spawns": [[0,0,55]],
  "anchors": { "grapple": ["Spine","Post*","Core"] },
  "intent": {
    "reachable": ["Deck","Ramp","Core","Ledge*"],
    "transit": ["Post*"],
    "reachableOnlyBy": { "Spine": "recoil", "Outrigger*": "grapple" },
    "ringOut": { "counterplay": "grapple", "minWindow": 1.0,
                 "from": ["Deck","Ledge*"] }
  },
  "sightlines": { "minClearFraction": 0.30, "maxClearFraction": 0.85 }
}
```

- **`roles` is mandatory.** A part with no declared role is rejected at resolve
  time, not flagged later. This is the "what is this ramp doing in here" defect
  made unrepresentable.
- **`ring: N`** rotates N copies about the map's Y axis (through the origin).
  Symmetry becomes a property of the spec rather than something to remember.
- **`ramp: "+z"`** makes a WedgePart. Measured in Studio: a WedgePart's surface
  rises along its own local **+Z** and is flat across X. Other axes are emitted
  by rotating and swapping the X/Z extents.
- **`transit`** marks a part whose top is not a destination - a post you
  wall-ride, a wall you climb. Without it the prover judges its 4x4 top as a
  floor and complains that nobody can stand there.
- **`reachableOnlyBy`** names the tech a surface is gated behind. If that tech
  is not in the movement profile the prover reports **UNVERIFIABLE**, never PASS
  and never FAIL.

Optional part keys: `yaw`, `shape` (`block`, `cylinder` upright, `ball`),
`material`, `color`, `themeRole` (takes colour and material from the spec's
`theme`), `solid`, `visible`, `grounded`, `decor` (greeble: real for raycasts,
never a destination), `barrier` (an invisible boundary wall, P16), `facing`
(door direction, P12), `terrainWater` + `lobes` + `organic` (a lobed terrain
water body, P14), `mesh` + `meshScale` + `biome` (place one of your models, P21),
`dressing_exempt` (with a reason, P13).

**Stairs.** `{"id": "Stair", "kit": "stairs", "roles": [...], "params": {"pos":
[x, y, z], "rise": 14, "run": 22, "width": 16, "step": 1.5, "yaw": 0}}` builds
half-height treads, each extruded to the base, climbing toward local +Z (`yaw`
180 climbs toward -Z). The resolver refuses a `step` above the profile's
auto-step, because every step would be an unclimbable ledge. `stairs` is the
only built-in kit; write everything else as plain parts.

Spec-level opt-outs, each needing a written reason and never allowed by silence:
`ground_is_parts` (see "Ground is terrain"), `parts_are_deliberate` (see "Mesh
first"), `open_edges` (a map with no boundary wall, P16).

---

## The movement profile

`profiles/<name>.json`. `default` is stock Roblox R15 (gravity 196.2, jump apex
6.37); `wallrun_example` is a custom-movement game at gravity 120 with wall
climb, wall jump, slide jump and trimp. Copy one and fill in your own game's
numbers. Every value carries a `src`:

| src | meaning |
|---|---|
| `config` | read straight out of the game's own config file |
| `derived` | computed from a config value plus physics, working shown |
| `measured` | produced by `scripts/luau/calibrate.lua` in a real playtest |
| `assumed` | **not verified** - the report lists these every run |
| `design` | a design intent, not a fact about the running game |

Abilities carry `shipped`. An ability with `shipped: false` is design intent
only, and anything depending on it comes back UNVERIFIABLE. That is how the
duel arena's grapple, dash and double jump are handled: they are in the arena
design and not in the game's movement config.

Run `scripts/luau/calibrate.lua` as a LocalScript in play mode to replace the
assumed values with measured ones. It reports through `print`, because
LogService via the playtest output is the only channel out of a running game
the MCP can read. The derivations, the stairs number and the ring-out
arithmetic are in `references/movement-numbers.md`; layout guidance (POI
spacing, landmarks, cover) is in `references/map-design.md`.

---

## The checks

`prove.py` runs every P check on every map, and the T checks on any spec with a
`terrain` block.

| | Check | Catches |
|---|---|---|
| P1 | Grounding | a platform declared grounded that floats |
| P2 | Standable surface | a top face with nowhere to actually stand |
| P2b | Recovery margin | a return climb that spends the whole wall budget |
| P3 | Intent match | unreachable high ground, **reachable-but-undeclared**, pockets with no way out |
| P4 | Anchor legitimacy | anchors that are invisible, non-solid, or out of range |
| P5 | Sightlines | an arena too enclosed to duel in or too open to hide in |
| P6 | Overlap | interpenetrating parts |
| P7 | Role coverage | a shipped movement tech with nowhere to use it |
| P8 | Symmetry | a ring of congruent parts that is not evenly spaced |
| P9 | Ring-out counterplay | a fall shorter than the ragdoll it is supposed to allow you to recover from |
| P10 | Coplanar surfaces | two overlapping faces at one height (they flicker) |
| P11 | Empty space | too much of the map with nothing within reach |
| P12 | Entrances | a door that faces nothing you can walk to |
| P13 | Feature dressing | a landmark or water body with a bare edge |
| P14 | Props in water | a prop standing in a lake |
| P15 | Clear routes | a prop blocking a declared route |
| P16 | Enclosure | a boundary with a gap, a barrier you can hop, or no boundary and no `open_edges` reason |
| P21 | Performance budget | too many unique meshes or textures per biome, a mesh over its triangle class budget, too many instances or shadow casters |

**Reachability is tri-state and must stay that way.** Any envelope model is an
approximation, and the two questions want the error to point opposite ways:
"can I reach the ledge" wants a conservative envelope, "can I reach outside the
map" wants a generous one. So both are run. `DEFINITE` means the conservative
envelope gets there, `MAYBE` means only the generous one does, `NO` means
neither. Never collapse MAYBE into either neighbour.

**On `--res`.** Surface sampling defaults to 4 studs (the duel arena: 1376
nodes, 0.9s; at 2.5 studs, 3552 nodes and 2.0s). Verdicts are stable across 5.0
down to 2.5, but a *marginal* surface can move `NO` -> `MAYBE` as resolution
rises, because a finer grid puts a node slightly nearer the edge it is jumping
from. On the duel arena the posts do exactly this: the nearest deck node is 20.0
studs away at res 4 and 19.25 at res 2.5, against a 19.75-stud slide-speed
envelope. That is information, not noise - a surface whose reachability depends
on where you stand to within a stud is one a player will fail half the time.
Re-run at a finer resolution before trusting any `NO` you were hoping would be
`MAYBE`.

**P21 needs triangle counts.** Give them in the spec's `"meshes"` table (or a
JSON file named by `"meshesFile"`), keyed by mesh name:
`{"tree_oak": {"tris": 812, "kind": "tree", "textures": ["oak_atlas"]}}`.
Class budgets: grass 120, rock 300, building 800, palm 1200, cliff 1500, tree
2500, landmark 3000-8000; at most 40 unique meshes and 12 unique textures per
biome. A placed mesh with no measured triangle count is UNVERIFIABLE, never
PASS. Raise a budget per map in `"budget"`, with a reason.

---

## GROUND IS TERRAIN. IT IS PROVEN ORGANIC, NOT PROMISED.

"A ground plane level for more than 120 studs is a bug" sat in bold in this
file while three maps in a row shipped on flat Part slabs. Prose does not stop a
flat map, so this is code:

- **`spec.py` refuses slab ground.** A ground-role part 64+ studs on a side is
  rejected unless the spec states `"ground_is_parts": "<reason>"` (a floating
  sky arena is the legitimate case; `sky_citadel` and `duel_arena` say so).
- **`scripts/terrain.py`** builds ground as Roblox SMOOTH VOXEL TERRAIN from a
  heightfield. A spec's `terrain` block declares LANDFORMS - a shape (lobed,
  domain-warped ellipse or polyline), a PROFILE of `[inside-distance, height]`
  points and an op (`smax` rise, `smin` cut, `set`, `terrace`) - plus graded
  PATHS, flattened building PADS, 3D CAVES, ZONES with an access rule (`always`,
  `swim`, `lowTideOnly`), and TIDE levels and gates. Output: heightfield,
  material map, masks, `terrain.json` and a preview PNG, all from one spec.
  `specs/meadow_island.json` is a worked example. **Outside a landform's first
  profile point it does not exist** (np.interp clamps; the first smoke run lifted
  the whole sea to 90 studs).
- **`scripts/checks_terrain.py`** runs inside `prove.py`, and each check FAILS
  the map it was written for (`--selftest` proves it on a flat map, a boxy map
  and an organic one):

  | | Check | Fails |
  |---|---|---|
  | T1 | Flatness | a plain over 120 studs across outside pads/paths, >10% flat land, pads over 25% of land |
  | T2 | Relief | under 48 studs of land relief, or fewer than 3 gentle ground LEVELS (beaches, shelves, terrace treads, plateau tops) |
  | T3 | Boxiness | any cliff REGION more than 50% aligned to the X/Z axes - the fingerprint of a rectangle |
  | T4 | Tides | a zone not reachable (or still reachable) as declared at LOW and HIGH tide; anyone stranded when the tide rises |
  | T5 | Caves | radius under 1.6x character height, grades over the design slope, a mouth that never meets daylight, a tide-gated cave the tide does not gate |
  | T6 | Coast | WARNs on a coastline without both cliffs and beaches |
  | T7 | Earthworks | a road needing more than 32 studs of fill or cut |
  | T8 | Cliff cover | WARNs on a lot of bare steep voxel cliff (see fact 2 below) |
  | T9 | Empty land | once the map is dressed (any part with a `mesh` or the `prop` role), over 35% of 64-stud dry land cells with nothing within 56 studs. P11 samples parts, so on a terrain map it defers here |
  | T10 | Spawn | no spawn, or one under water at high tide, on ground over 20 degrees, buried in the terrain, or dropped from high above it |

  T2 and T3 were each wrong on first contact and the reasons are in their
  docstrings: a histogram of all heights has no peak on a steady slope, and a
  map-wide average dilutes a local box below any limit.
- **Studio:** `serve_map.py` serves the heightfield as 3-byte-per-column binary
  chunks; `scripts/luau/build_terrain.lua` writes them with WriteVoxels (partial
  top-voxel occupancy is what makes it smooth), carves caves with Air, then fills
  water below the tide line. It runs as a BACKGROUND task and reports through
  `workspace.Terrain` attributes, because a big map outlasts an execute_luau call.
  `scripts/luau/tide.lua` moves the water between the tide levels one voxel band
  at a time and turns every `TideGate`-tagged volume into an undertow at high
  tide - the same rule T4 proves with. `scripts/luau/verify_terrain.lua` checks
  the BUILT voxels against the heightfield by numbers (on a real island build:
  484 columns, worst error 2.31 studs, every sea column wet, both caves carved) -
  it needs no screenshot, so it works with Studio in the background.

**Studio facts about terrain, all measured:**

1. **Smooth terrain's surface sits about 2 studs ABOVE heightfield + lift**
   (half a voxel; 1.9-2.3 at 11 probed points). Anything placed at the raw
   heightfield value is buried 2 studs deep. T10 checks spawns against it; give
   a part or a mesh standing on terrain the same 2 studs.
2. **Detail noise on a cliff becomes a field of tiny triangles.** Roblox meshes
   the heightfield at 4-stud voxels, so roughness on steep ground reads as
   crushed crystal, never as a clean rock face. `terrain.py` smooths steep
   ground instead of roughening it. To get faceted cliffs, cover them with your
   own cliff models.
3. **Terrain water ends in a hard square at the map edge.** Filling voxels to
   the horizon is millions of voxels; `horizon_ocean.lua` rings the map with a
   shallow band of real terrain water over a dark floor, so it matches by
   construction, and `tide.lua` moves it with the tide.
4. **An inland map has no water.** With the tide below every column the water
   fill region inverted and failed with "Region is too large" after the ground
   was built; `build_terrain.lua` now skips water when the tide is below the
   lowest ground.
5. `Terrain.Decoration` is not a scriptable member from plugin context.

---

## Building it in Studio

**The runbook is a file.** `scripts/build_map.py <spec> [--out folder]
[--serve] [--asset-ids ids.json]` runs prove -> plan -> terrain in order, writes
`report.json`, `plan.png` and `terrain/`, and stops on a FAIL. With `--serve` it
starts `serve_map.py` and prints the bootstrap and the loaders. Then, through
`execute_luau`:

1. **The bootstrap** (`scripts/luau/build.lua` with the port filled in): parts,
   meshes, spawns, the kill plane, folders; removes the place's template
   SpawnLocation and Baseplate. On a terrain map it leaves the voxels alone.
2. **`/build_terrain.lua`**, **`/horizon_ocean.lua`**, **`/tide.lua`** for a
   terrain map: background tasks, poll their attributes.
3. **Prove the spawn in a playtest.** `scripts/luau/spawn_probe.server.lua` as
   a ServerScriptService Script, start a playtest, read the `SPAWN_PROBE ok|FAIL`
   lines (floor material, humanoid state, drop), stop. An edit-mode check can say
   the spawn is on dry, flat, reachable ground and a player can still fall
   through the world: a new place's template SpawnLocation at (0, 0.5, 0) sat 85
   studs inside an island's ground with every terrain check green, and it was
   the only spawn after the whole map was built. **A playtest does not start
   while the PC is locked or on remote control**: start_playtest reported
   running and the output log had no play session at all.
4. **Verify the place** (below), then **look** at it.

Two transports, chosen by size:

| | Use | Why |
|---|---|---|
| `emit.py --lua` | small maps | paste into `execute_luau`; the map appears in the session you are driving |
| `emit.py --rbxmx` | large maps | Insert from File. Asking Studio to run 20,000 `Instance.new` calls parsed out of a multi-megabyte string takes minutes and can hang the plugin thread; the XML goes through Studio's native deserialiser |
| `serve_map.py` | terrain, meshes, anything big | the geometry goes over HTTP as JSON and the builder fetches it; HttpService works from plugin context |

`scripts/blockout.py --map design/map.json --out src/workspace/Map` is the
smallest playable placeholder for a game's `layout` block (plots on a ring, or a
tower-defense trail with `start` and `goal` markers): plain anchored Parts,
deliberately ugly, written as an `.rbxmx` under the Rojo-synced folder so the
core loop can be PLAYED before any art exists. A placeholder must be visibly one.

**Screenshots for a human:** `capture_receiver.py` + `luau/capture_views.lua`.
When you are away from the PC (remote control), the MCP capture only reaches the
agent and desktop grabs fail unless Studio is foreground. Run the receiver in
the background, emit the tour with `capture_receiver.py --emit-lua views.json`,
run it through execute_luau, poll `workspace:GetAttribute("CaptureTour")`, then
look at the PNGs. Camera, capture and pixel read live in one script, so frames
cannot come back one view late. A capture can also hand back a STALE frame;
`luau/sample_view.lua` proves freshness with a 6-bit witness of neon cubes and
reads rendered colours at world points as numbers.

---

## Placement verification

Three checks, and they answer different questions. Only the third can catch a
prop in the wrong place.

| Check | Question |
|---|---|
| `prove.py` | is the SPEC playable? |
| `luau/verify_build.lua` | is the PLACE well formed - anchored, foldered, spawns grounded, no default-grey parts, collidable meshes colliding? |
| **`luau/verify_placement.lua`** | **does the place match the spec, instance by instance?** |

`verify_placement.lua` re-fetches the payload the map was built from and diffs
every instance against it, reporting missing, misplaced, floating and clipping
props. Set `PORT` to the `serve_map.py` port. `luau/verify_ground.lua` checks
that nothing - part or terrain voxel - sits on y=0. **Verify after every build.**
Target is `MISPLACED=0, worstDelta=0.000`.

**Meshes are why placement verification exists.** A Part is placed by CFrame and
is either right or obviously wrong. A Model is placed by its PIVOT, and:

> **A Model's pivot is its bounding-box centre ONLY while it has no
> PrimaryPart.** Set one and the pivot silently becomes that part's centre, so
> every placement shifts by however far that part sits from the middle.

Setting `PrimaryPart` on the cached assets put **all 176 mesh props out by up to
16 studs**, with nothing erroring and every part correct. A wide screenshot did
not show it. The fix is to never trust the pivot: orient the model, read
`GetBoundingBox()`, then translate the measured difference.

```lua
inst:PivotTo(CFrame.Angles(0, math.rad(yaw), 0))
local cf, size = inst:GetBoundingBox()
inst:PivotTo(inst:GetPivot() + (target - cf.Position))
```

The same run also caught four market stalls floating 12.8 studs over the plaza -
a height carried over from a different map's spec - and seven props clipping
into other props, which `_prune_scatter_collisions` in `spec.py` now removes at
resolve time.

### Measure in world space

`Model:GetBoundingBox()` returns the box **in the model's own frame**. Rotating
a model does not change the `size` it reports. Auditing a boundary ring with it
"proved" that every east and west segment had a 21-stud gap between it and its
neighbour, and that the ring was unrotated. Both were false: in world space the
segments measure 17.7 x 43.0, correctly turned, and overlap by 4 studs.

To audit a placement you must build the **world AABB** from part corners:

```lua
for _, d in ipairs(model:GetDescendants()) do
    if d:IsA("BasePart") then
        for _, sx in ipairs({-0.5, 0.5}) do  -- and sy, sz
            local w = d.CFrame:PointToWorldSpace(Vector3.new(
                d.Size.X * sx, d.Size.Y * sy, d.Size.Z * sz))
```

A wrong measurement is worse than no measurement: it sends you rewriting code
that was already correct. **And beware bucketing by proximity.** Classifying
segments into sides with `math.abs(c.Z + 226) < 40` puts the corner segments of
the east side into the north bucket, which makes one side look short and another
look long. If a per-side statistic looks lopsided, suspect the classifier first.

---

## Traps, all measured

1. **PathfindingService lies in edit mode.** See the table above.
2. **A WedgePart rises along its own +Z.** Verified by raycasting a 10x10x10
   wedge at five z values: `z=-4.5 -> y=0.50` through `z=+4.5 -> y=9.50`, flat
   across x.
3. **`capture_screenshot` needs the Studio window RESTORED, not merely running.**
   A minimised window fails with a message blaming *viewport colour*. Check
   `IsIconic` before believing anything else.
4. **Aim the edit camera by writing `Camera.Focus` AND `Camera.CFrame`
   together.** Studio re-derives orientation from Focus every frame, so a bare
   CFrame write moves the eye and then re-points it at the stale focus.
5. **The default Baseplate's top face is at y=0.** A deck whose top is also at
   y=0 is coplanar with it and the two z-fight. The builder removes it.
6. **Auto-step does not apply along a continuous ramp.** Sampling the duel-arena
   ramp at 4 studs gives a 2.6-stud rise per node, which read as eight
   unclimbable steps and split one ramp into eight components. Same-part
   neighbours are judged on surface slope instead.
7. **A wall jump throws you AWAY from the wall.** Without a direction test the
   envelope allowed a jump off a ramp's side face to travel 30 studs backwards
   over the wall onto a post - and, because the spurious route depended on
   nearby geometry, it made a perfectly symmetric 4-fold ring return asymmetric
   answers. Asymmetric results on symmetric geometry always mean a bug.
8. **Probe walls at two heights, not one.** A player on a ledge at y=-14 must
   climb the deck's side face, which spans y=-12..0, so a single probe at +1.5
   passes underneath the very wall the recovery depends on.
9. **Boundary detection must count only nodes you could WALK to.** Counting
   every nearby node at any height let a platform hovering over the deck fill
   the deck's grid, so the deck edge beside it stopped registering as an edge
   and no jump was ever tested from there. Found by the self-test, not by
   inspection.
10. **Size the kill plane off the LOWEST ring-out edge.** Solving from the
    highest one sized the plane off the outriggers and left the deck 0.26s
    short.
11. **The kill plane is not the play volume.** Sized off `bounds` it was exactly
    the play volume, so a player launched out of the arena fell past its edge
    forever. `emit.py` sizes it at three times the play volume plus 400 studs.
12. **Stairs are half-height.** Auto-step is about 2 studs; a 3-stud step is an
    unclimbable ladder (`references/movement-numbers.md`). The resolver refuses
    stairs whose step exceeds the profile's `autoStep`.
13. **Asset upload needs credentials the MCP does not have by default.**
    `upload_decal` fails with *No auth configured*; it wants `ROBLOSECURITY` or
    `ROBLOX_OPEN_CLOUD_API_KEY`, and reports "no auth configured" even when a
    perfectly good `ROBLOX_API_KEY` is set. Upload with roblox-3d-model's
    `upload_asset.py` (Open Cloud, `ROBLOX_API_KEY`) instead.

---

## NEVER LET ANYTHING SIT ON y=0

**This bug has shipped twice. Verify it after every single build.**

Studio draws its editor grid at exactly `y = 0`. Any surface landing there gets
the grid painted across it - the "weird square pattern". It is editor-only and
never appears in a published game, but it makes finished work look broken.
Run `scripts/luau/verify_ground.lua` (paste into execute_luau) after every build.

**Occurrence 1:** a 470-stud ground slab had its top at y=0. Fixed by lifting
the whole map 0.5 studs.

**Occurrence 2:** every PART was correctly above zero and the LAKE was not. A
part-only check passed. The cause:

> **TERRAIN QUANTISES TO A 4-STUD VOXEL GRID.** A 0.5 stud lift is rounded away
> entirely. Terrain cannot be nudged by fractions of a stud.

**Occurrence 3:** the lift was only ever applied on the serve route, so maps
built with `emit.py` sat on the grid whatever the spec said (a farm map declared
lift 8 and verify_ground found 30 surfaces at exactly y=0.00). The lift is now
applied to the resolved tree, spawns included, so every transport agrees.

Rules, all needed:

1. **`volume.lift` must exceed one voxel (4 studs).** Default is **8** in every
   builder, and it should stay a multiple of 4 so parts and terrain agree. The
   spec stays authored around y=0; the map is raised at build time.
2. **Plan every terrain surface on an exact multiple of 4.** Not "about 2 studs
   down" - exactly 4, or 8. `terrain.py` refuses tide levels that are not.
3. **Two materials must never share a voxel band.** They do not blend, they
   fight, and the solid one wins whole voxels. A rock basin and its water
   overlapping by less than a voxel put grey slabs through the lake surface, and
   later flattened the whole lake to rock. The working layout is:

   | Band | Content |
   |---|---|
   | -4 .. 4 | rock basin |
   | 4 .. 8 | water, surface at 8 |
   | 8 | ground plane top (`lift`) |

`verify_ground.lua` reads the terrain voxels as well as the parts, because the
second occurrence was invisible to a part-only check.

---

## MOST MAPS ARE BOUNDED - BUILD THE BOUNDARY AS TWO THINGS

Almost every Roblox map is an arena with an edge, and the edge is the piece most
likely to look like a boundary rather than like scenery. Build it as **two
separate things**:

- **scenery** is what the player looks at: your own cliff or wall models, or
  terrain, turned to face inward
- the **invisible wall** is what stops them: one part per side with
  `"barrier": true`, `"visible": false`, running the full length of the declared
  bounds and overlapping at the corners

**Never contain a player with mesh collision.** A tiled ring has a seam at every
segment and mesh collision is per-triangle: a player will find the seam that
lets them through, and the mesh gives them footholds to climb on the way. P16
walks the whole perimeter in 4-stud steps looking for a gap in the BARRIER and
ignores the scenery entirely. It also fails a barrier with ground built up
beside it: a 12-stud wall with a 10-stud terrace against it is a 2-stud wall.

What placing the scenery got wrong first, each caught by looking rather than by
a check:

1. **The ring must stand ON the ground.** Placed at 248 when the ground stopped
   at 235, the whole boundary hung off the edge. Every check passed, because
   boundary scenery is decor and decor is exempt from grounding. There is no
   ground outside the boundary by definition, so nothing may be placed there.
2. **Sink the ring about 7 studs.** Sitting it exactly on the surface leaves
   slivers of open sky under the segments, visible as a bright line along the
   foot of the cliff from anywhere inside the map.
3. **`ScaleTo` is UNIFORM - scale from what you care about.** Scaling a segment
   to fill its span applied the same factor to its height, producing a 63-stud
   cliff from a declared 30. Decide the scale from the dimension that matters
   (here, height), overlap the segments and keep the scale near 1.

**Judge a boundary from INSIDE, at head height.** The outside view is not a view
any player will ever have, and it is the one that looks most alarming. An open
map with no wall at all (a sky arena whose edge is the ring-out) declares
`"open_edges": "<reason>"`.

---

## Meshes: placing your own

A mesh placement is a part that names a `mesh`. **It is still a Box in the
resolved tree** - it has to be, or the prover goes blind and a forest stops
blocking sightlines. Give it the model's MEASURED size; the builder clones the
model, scales it by `meshScale`, and puts its base on the box's bottom face.

```json
{ "id": "Oak1", "mesh": "tree_oak", "size": [14, 22, 14], "pos": [40, 11, -30],
  "yaw": 35, "roles": ["prop"], "decor": true }
```

Mesh ids come from your own `{name: assetId}` JSON: `build_map.py --asset-ids`,
`serve_map.py --asset-ids`, or the spec's `"assetIdsFile"` (relative to the
spec). A mesh with no id is reported as MISSING at build time, never silently
skipped. `build.lua` loads each asset once into a `ServerStorage` cache keyed by
its `AssetId` attribute and clones per placement (176 props from 12 `LoadAsset`
calls); a regenerated mesh gets a new id, which is what invalidates the cache.
For meshes installed in edit mode from your own placement list, use
`luau/install_dressing.lua` and save the place.

What the builder depends on, all measured:

| Fact | Why it matters |
|---|---|
| Stud scale: 1 Blender unit imports as exactly 1 stud | sizes in the spec are the model's real size |
| Origin at the **base centre** | an asset drops at a ground position with no per-asset offset |
| **The front of an imported asset is Roblox -Z** | a door modelled on Blender -Y lands at local -Z. Measure a new model's front before trusting it: clone, `PivotTo(CFrame.new())`, print the door part's offset |
| Parts named `asset__role` (`cottage__stone_light`) | the theme colours each part by role on arrival. Match the role with `"__([%a_]+)"` - `%a+` stops at the underscore, the palette lookup misses SILENTLY and the mesh keeps default grey (that shipped 361 grey parts) |
| **Roblox names an imported MeshPart after the glTF MESH DATA, not the object** | set `obj.data.name = obj.name` before export, or every part arrives as `Cube.114` and no role resolves |
| Upload as `Model`, never `Mesh`; textures as `Image`, never `Decal` | both wrong choices succeed and come back Approved, and only one of each works |

**NEVER TYPE AN ASSET BOUND.** A bounds table carried a comment saying the
numbers were "measured from the generated glbs". They were not - they were typed
from the generator's parameters. An audit against the real exports found:

| asset | declared | measured | drift |
|---|---|---|---|
| mound | 60 x 6.2 x 60 | 53 x 11.7 x 52.7 | **47%** |
| cliff | 40 x 34 x 16 | 42.3 x 53.8 x 17.4 | **37%** |
| lilypad | 4.1 x 0.3 x 4.3 | 4.1 x 0.25 x 4.3 | 20% |

The mound had been REGENERATED taller and nobody updated the table, so every
placement, overlap test and density sample had been reasoning about a shape that
no longer existed. Measure the exported file. **A guessed bound is a wrong
position.**

**MESH COLLISION IS ON BY DEFAULT, WITH A NAMED EXCEPTION LIST.** The asset
cache once set `CanCollide = false` on every part of every mesh, so a player
walked through every tree, house, market stall and the entire boundary cliff.
Nothing errored, nothing looked wrong in any screenshot, and no check covered
it - it is only discoverable by walking into something. `build.lua` sets
collision **per instance**, hardcoded rather than a spec option:

```lua
local WALK_THROUGH = {lilypad = true, veg_patch = true, crop = true,
                      grass = true, flower = true}
```

Everything not named there collides, with `CollisionFidelity.Box`. Wrong in the
permissive direction makes a map unplayable; wrong in the strict direction just
trips someone on a lilypad. `verify_build.lua` fails on any collidable-class
mesh part with collision off.

**Static scenery lives in the place, not in a runtime script.** A map's 336
meshes cloned by a server service at boot worked and passed every gate, but the
world was empty in edit mode and nothing was in the saved place. And never put
runtime-made instances inside a Rojo-managed subtree: a runtime dresser placed
897 meshes perfectly, then Rojo reconnected and every tree vanished, because
Rojo reconciles `Workspace.Map` against its source and deletes what is not
there. That is Rojo working correctly, and it reads exactly like Rojo being
broken. `MeshId` is not settable from a Rojo `.model.json`; in an `.rbxmx` it is
an ordinary `<Content>` property, so bake meshes into the map's `.rbxmx` (edit
it with an XML parser, never a regex: a part carrying a PointLight has a nested
`<Item>`), or install them in edit mode and save.

---

## THE TWO RULES THAT MATTER MOST FOR LOOKS

The prover checks whether the map WORKS; it has nothing to say about whether it
looks like a game anyone would open. Judge that from a wide screenshot before
calling a stage done.

### 1. Build from a reference image, never from imagination

Search for a reference, **download it, and actually look at it**, then build to
what it shows.

```bash
# find one, download it, then READ it - do not describe it from memory
curl -sL -o refs/cottage.jpg "<image url>"
```

Reasoning about what a cottage looks like produced a box with a lid, three times
running. One reference produced six concrete corrections in a single look: the
roof is as tall as the walls, the gable faces front, half-timbering carries the
character, windows are round and arched rather than rectangles, nothing is
plumb, and the building meets the ground on a mound. The cost is one search and
one `curl`; the alternative is several rounds of guessing. `scripts/theme.py
extract refs/*.png --name my_map` turns reference images into a palette theme.

### 2. Mesh first. Parts are the exception, not the default

**This is GATED, not advised.** `spec.py` refuses to load a spec that builds a
mesh-class kit (tree, treeline, pine, rock, boulder, scatter, cottage, house,
hut, stall, cart, mound) out of parts. Opt out per spec with
`"parts_are_deliberate": "<reason>"` - never by silence.

Why it is a gate: a shipped map had `grep -c mesh design/map.json` returning
**zero** - 75 scatter entries, 16 trees, 7 treelines and a cottage, all parts.
The prover passed all 16 checks the whole time - reachable, sealed and lit are
all things a map made entirely of boxes does perfectly. Every rule was already
written down. Being written down was not enough.

| Use a mesh for | Because |
|---|---|
| trees, bushes, rocks, boulders | organic shapes; also 1 instance instead of 5 |
| houses, stalls, carts, fences | detail that parts can only fake |
| ground mounds, lake beds | a squashed dome is not expressible as a part at all |
| anything repeated more than a few times | instance count is the performance lever |

**A worked example of why.** A wide shallow ground dome sized (60, 11, 60) was
built as a `Ball` part. A Roblox Ball takes its diameter from the **smallest** of
the three size components, so that "60-stud dome" was an 11-stud sphere. There
is no part that makes a squashed dome.

A greybox is the exception the gate allows for: boxes standing in for buildings
while the layout is proven. A placeholder must be visibly one, and it is an open
debt until a mesh replaces it.

---

## Lighting

`scripts/lighting.py` - five presets, applied as generated Luau. A theme's own
`lighting` block is layered on top.

```bash
python scripts/lighting.py --list
python scripts/lighting.py golden_hour --theme sky_citadel -o lighting.lua
```

| Preset | Use |
|---|---|
| `stylised_day` | bright cartoon outdoors, the default |
| `golden_hour` | low warm sun, long shadows - the thumbnail preset |
| `flat_cartoon` | unshaded retro. Needs `CastShadow` off on every part |
| `overcast` | neutral and unflattering, for judging form not mood |
| `moonlit` | cold night. Needs light sources IN the map or it is just dark |

**Measured the hard way:**

1. **Atmosphere does nothing without a Sky.** Roblox requires at least one
   `Sky` in Lighting for Atmosphere to affect the scene. Every preset carries one.
2. **`Lighting.Technology` cannot be set OR READ from plugin context** -
   "lacking capability RobloxScript". Everything else writes fine. Each property
   is wrapped in its own pcall and the applier reports what it could not set.
   Set Technology by hand; without `Future` the scene renders noticeably flatter.
3. **Roblox Atmosphere is far stronger than a palette suggests.** Density 0.36
   with Haze 1.7, derived from a sky colour, turned a 300-stud map into a blue
   fog bank. Outdoor presets sit at 0.08-0.15.
4. **A saturated `ColorCorrection.TintColor` multiplies the whole frame** and
   must stay near-white unless a strong grade is the actual intent.
5. **`ColorShift_Top` is ADDITIVE, not a tint.** Set to a near-white
   (255,244,224) it bleached a whole test scene pale icy blue. Working values
   are around (12,10,6) to (18,14,8).
6. **Blue ambient times blue albedo compounds.** With a blue-tinted
   OutdoorAmbient, blue-grey stone in shade rendered as saturated navy. Keep
   ambient near-neutral and let the surface colour carry the hue.
7. **Clear the place's OWN instances by CLASS, not by name.** Roblox places ship
   with their own `Sky`, `Atmosphere`, `Bloom`, `SunRays` and `DepthOfField`; an
   applier that only deletes what it named itself leaves two of each, fighting.

```lua
for _, c in ipairs(Lighting:GetChildren()) do
    if c:IsA("Sky") or c:IsA("Atmosphere") or c:IsA("PostEffect") then c:Destroy() end
end
```

Change one lighting value at a time and compare; do not hand a feedback loop a
knob you have not measured the response of. `ExposureCompensation` is the dial
worth knowing beyond the presets: a negative value with a raised `Brightness`
gives the "crispy" look developers use to kill neon glare.

`scripts/luau/ambient.lua` is installed by the builder: slow, small motion on
tagged instances. **TweenService cannot tween a Model** - only its PrimaryPart
moves; weld to the PrimaryPart or tween a CFrameValue and `PivotTo`.

---

## Round geometry and organic water

Roblox `Part.Shape` supports `Cylinder` and `Ball` at the same cost as a
`Block`, so a plaza, silo or well should never be a rectangle. Three measured
facts, and mixing any two of them causes a visible bug:

| Thing | Axis / rule |
|---|---|
| `Part.Shape = Cylinder` | axis along the part's **X**; diameter from `min(Y, Z)`. An upright cylinder needs a 90 degree roll about Z and swapped extents (the builder does this for `"shape": "cylinder"`) |
| `Part.Shape = Ball` | diameter from the **smallest** of the three components. **A squashed dome is impossible** - use a mesh |
| `Terrain:FillCylinder` | axis along the CFrame's **UP (Y)**. Do NOT rotate it |

The last two conventions disagree, and that cost two renders: rotating a
`FillCylinder` by 90 degrees to match the Part convention tipped a lake basin on
its side and pushed a grey dome up through the water. The prover treats every
shape as its bounding box, which is conservative.

A rectangular lake never reads as natural. Keep Terrain water - it has waves,
reflection, buoyancy and swimming that no part can fake - but fill it as a
**ring of overlapping cylinders around a lobed outline** (`"terrainWater": true,
"organic": true, "lobes": 7` on a part), not one `FillBlock`:

```lua
wob = 1 + 0.18*sin(a*lobes + 0.7) + 0.10*sin(a*(lobes+2) + 2.1)
```

**Fill the basin FIRST, as one piece, ending below the water.** Filling a rock
ring per lobe let each lobe's rock intrude into its neighbour's water and punch
grey slabs through the surface.

**One outline, not three copies.** `scripts/outline.py` owns the lake shape.
The builder fills it, whatever dresses the bank places props around it, and P14
checks nothing stands in it - and when each carried its own constants they
disagreed twice in one afternoon: the bank was placed at 0.43-0.49 of the pond
size while the water reached 0.51, so every rock sank; and the builder ignored
the pond's yaw while the bank applied it, so a 12 degree disagreement on a lobed
outline sank the props on one side and stripped the other bare. Derive positions
by MARCHING (`outline.bank_point`), not by arithmetic: adjacent discs bulge
outward between sampled angles, so the true edge is always further out than the
single-disc formula says.

**Flat things block props too.** Water (an invisible, non-solid marker sunk below
the ground) and paths (under a stud thick) both fail a "solid and taller than
the clearance" blocker test, so trees stood in the lake and boulders landed on a
walking route. Both are judged in PLAN now (`_overlaps_plan`, `outline.in_water`)
and checked by P14 and P15. Exempt what belongs there: `outline.FLOATS`
(lilypads) is shared by the prune and by P14, because a second copy of the list
once reported an emptied lake as passing.

---

## How this skill is kept honest

**WHEN A HUMAN FINDS A DEFECT, WRITE A CHECK.** If someone looking at the map
finds something wrong, the fix is **not** to correct that map - it is to add the
check that would have caught it, then fix the map. P1-P9 ask "is the built
geometry what the spec declared", and every one of them can pass on a map that
is obviously wrong to a person. P10-P13 exist because a human had to point each
of them out:

| Check | The complaint it came from |
|---|---|
| **P10 Coplanar surfaces** | the central circle looked glitchy: a plaza deck and rim both topping at y=1.20 flickered |
| **P11 Empty space** | a lot of empty space, and players have short attention spans |
| **P12 Entrances** | a door should face a position that a path can reach |
| **P13 Feature dressing** | the corners of the lake were empty, where there had been rocks |

P13 is the sharpest lesson: switching a pond to Terrain water **silently removed
the rock ring around it**. Every geometry check still passed.

**Tuning a check is not the same as weakening it.** P10 was correctly noisy at
first and needed three genuine exemptions - trim thinner than 30% of the face it
sits on, a shared area under 12 studs squared (invisible in game), and walkable
route surfaces, which are *meant* to meet at one height. Each is a stated reason,
not a threshold nudged until the number went green. Where a threshold really is
wrong for the genre, say so in the spec rather than quietly editing it. Expect
the checks to pull against each other: adding props to satisfy P11 pushed P5
sightlines below its floor. That tension is the design space.

**SCOPE A NEW CHECK BEFORE TRUSTING IT.** P15's first version reported eight
failures, all deliberate architecture; P14's first version reported 216 false
positives. A check that fires on correct work will be ignored, and then it is
worse than no check. Narrow it to the defect it was written for, and say in the
docstring what it deliberately does not look at.

**VERIFIERS MUST FIND THEIR OWN TARGET.** `verify_build.lua` once had a map name
hardcoded at the top; a later map had another name, so every run returned "not
found" and was skipped - while 361 mesh parts sat in the map wearing default
grey. The check for exactly that defect was already written, inside the file
that could not run. The verifiers now locate the map themselves.

**THE PIPELINE MUST LIVE IN FILES, NOT IN THE CONVERSATION.** For most of this
skill's life the real builder was typed inline into `execute_luau` and never
written down; recovering it from a chat transcript recovered a PRE-FIX version,
which put the lake back on its side. The builder is `scripts/luau/build.lua` and
the runbook is `scripts/build_map.py`. If you find yourself pasting geometry
code into a tool call, stop and put it in the file first.

**What this skill takes from the common "building maps" convention:** a folder
hierarchy, not a flat Model (`Terrain/Structures/Landmarks/Props/Spawns` under
one root, with an `Origin` part at (0,0,0) as PrimaryPart), and verification of
the PLACE, not just the spec. Deliberately not adopted: "all structures must
connect to the ground plane" (a sky map is the counter-example, and a common
genre), and the stateful chunked build-in-Studio process (the spec file IS the
state, so Studio is written once from a description that can be re-emitted).

---

## Known gaps

- **Dressing is not part of this skill.** It builds and proves layout; props,
  buildings, trees, materials and textures are yours to place (`mesh` parts).
- **Only `stairs` is a built-in kit.** Everything else is written as plain parts.
- **P1 grounds against parts only.** A part standing on terrain takes its y from
  the terrain output (pad heights in `terrain.json`, `height.npy`) plus the
  ~2-stud surface bias; leave `grounded` off it.
- **Rotation is yaw-only.** Roblox greybox is overwhelmingly axis-aligned or
  Y-rotated; arbitrary rotation would need a full SAT for nothing.
- **The wall-tech envelope is an over-approximation** even in the conservative
  pass, because climb budget is modelled as a height allowance rather than as
  the time-based resource it actually is. This is why MAYBE exists.
- **`ragdollRecovery` cannot be measured by `calibrate.lua`** - it belongs to
  the game's own ragdoll code. Time it by hand; P9 is directly sensitive to it.
- **Nothing here judges whether a map is fun.** By design.

## Files

| File | Role |
|---|---|
| `scripts/spec.py` | load, validate and resolve a spec into one tree; the slab-ground and mesh-first gates; built-in stairs |
| `scripts/prove.py` | P1-P9, plus the design checks (`checks_design.py`), budget (`checks_budget.py`) and terrain checks (`checks_terrain.py`) |
| `scripts/reach.py`, `geom.py`, `outline.py` | reachability envelopes, raycasts, the shared lake outline |
| `scripts/plan.py`, `preview.py` | the annotated plan PNG; a quick 3D look |
| `scripts/terrain.py` | heightfield, materials, caves, preview |
| `scripts/emit.py`, `serve_map.py`, `build_map.py` | Luau / rbxmx emitters, the HTTP server for Studio, the runbook |
| `scripts/blockout.py` | a playable placeholder from a game's `layout` block |
| `scripts/theme.py`, `lighting.py` | palettes from reference images; lighting presets |
| `scripts/capture_receiver.py` | receives screenshots from `luau/capture_views.lua` |
| `scripts/verify_map.py` | prover self-test (11 sabotages) |
| `scripts/luau/build.lua` | THE builder (bootstrap) |
| `scripts/luau/build_terrain.lua`, `tide.lua`, `horizon_ocean.lua` | terrain voxels, tides, the ocean ring |
| `scripts/luau/verify_build.lua`, `verify_placement.lua`, `verify_ground.lua`, `verify_terrain.lua` | verify the place |
| `scripts/luau/spawn_probe.server.lua`, `calibrate.lua` | playtest probes |
| `scripts/luau/ambient.lua`, `install_dressing.lua`, `sample_view.lua`, `capture_views.lua` | ambient motion, edit-mode mesh install, rendered-colour sampling, screenshot tour |


---
## Reference Module: `roblox-world-building`

# World building with code

## Parts and models

```luau
--!strict
local function makePart(size: Vector3, cframe: CFrame, props: { [string]: any }?): Part
	local part = Instance.new("Part")
	part.Anchored = true
	part.Size = size
	part.CFrame = cframe
	part.TopSurface = Enum.SurfaceType.Smooth
	part.BottomSurface = Enum.SurfaceType.Smooth
	for key, value in props or {} do
		(part :: any)[key] = value
	end
	return part -- caller sets Parent last
end

local floor = makePart(Vector3.new(64, 1, 64), CFrame.new(0, 0, 0), {
	Material = Enum.Material.Slate,
	Color = Color3.fromRGB(90, 90, 100),
})
local model = Instance.new("Model")
model.Name = "Arena"
floor.Parent = model
model.WorldPivot = floor.CFrame
model.Parent = workspace
model:PivotTo(CFrame.new(0, 10, 0) * CFrame.Angles(0, math.rad(45), 0))
```

- Set properties first, **parent last** (one replication/physics insert). Anchor static geometry.
- Move/rotate models with `PivotTo`/`GetPivot`; `Model.WorldPivot` / `PrimaryPart` define the pivot.
- Group logically related parts in Models (streaming, LOD, `ModelStreamingMode`), not giant containers.
- Decorative parts: `CanCollide/CanTouch/CanQuery = false`, `CastShadow = false` for tiny details.
- Materials: `Enum.Material.*`; custom looks via `MaterialVariant` in `MaterialService` (set
  `part.MaterialVariant = "Name"`) or `SurfaceAppearance` on MeshParts (PBR). `Decal.Texture` is
  superseded by `ColorMapContent`.
- Many identical meshes are cheap (instanced); many unique meshes/unions are not.

## Lighting

| Property | Guidance |
| --- | --- |
| `Lighting.LightingStyle` | `Realistic` (naturalistic) or `Soft` (stylized). Replaces the superseded `Lighting.Technology`. |
| `Lighting.PrioritizeLightingQuality` | Prefer quality (e.g. shadow maps with Soft) vs performance on lower-end devices. |
| `ClockTime` / `GeographicLatitude` | Sun position; animate `ClockTime` for day/night. |
| `Brightness`, `ExposureCompensation`, `Ambient`/`OutdoorAmbient` | Overall exposure and fill light. |
| `EnvironmentDiffuseScale`/`EnvironmentSpecularScale` | Skybox contribution to lighting and reflections. |
| Children | `Atmosphere` (haze/density, replaces fog), `Sky`, `Clouds` (in Terrain), `BloomEffect`, `ColorCorrectionEffect`, `ColorGradingEffect`, `DepthOfFieldEffect`, `SunRaysEffect`, `BlurEffect`. |

```luau
--!strict
-- Server: smooth day/night cycle (one full day every 20 minutes).
local Lighting = game:GetService("Lighting")
local RunService = game:GetService("RunService")

local DAY_LENGTH_SECONDS = 20 * 60

RunService.Heartbeat:Connect(function(deltaTime)
	Lighting.ClockTime = (Lighting.ClockTime + deltaTime * 24 / DAY_LENGTH_SECONDS) % 24
end)
```

For per-frame visual changes, prefer computing `ClockTime` on each client from
`workspace:GetServerTimeNow()` (no replication traffic, perfectly smooth). Local lights: `PointLight`,
`SpotLight`, `SurfaceLight` — few with `Shadows = true`.

## Terrain

```luau
--!strict
local terrain = workspace.Terrain

terrain:FillBlock(CFrame.new(0, -10, 0), Vector3.new(512, 20, 512), Enum.Material.Grass)
terrain:FillBall(Vector3.new(0, 0, 0), 24, Enum.Material.Air) -- carve a crater
terrain:FillBlock(CFrame.new(40, -2, 0), Vector3.new(30, 4, 30), Enum.Material.Water)
terrain:FillCylinder(CFrame.new(-40, 5, 0), 20, 8, Enum.Material.Rock)
```

- Bulk generation: build a `Region3` (aligned with `:ExpandToGrid(4)`) and use `ReadVoxels`/`WriteVoxels`
  with materials/occupancy arrays (4-stud voxels), in chunks, yielding between chunks.
- `terrain:Clear()`; water look via `Terrain.WaterColor`, `WaterWaveSize`, etc.
- Procedural heightmaps: sample `math.noise(x * scale, z * scale, seed)` with octaves; use a `Random.new(seed)`
  for deterministic worlds; generate on the server or use Parallel Luau for heavy math.

## In-game solid modeling and destruction (GeometryService)

```luau
--!strict
local GeometryService = game:GetService("GeometryService")

-- Punch a hole through a wall (e.g. explosions, building games).
local function carve(wall: BasePart, cutter: BasePart): { Instance }?
	local ok, results = pcall(function()
		return GeometryService:SubtractAsync(wall, { cutter }, {
			CollisionFidelity = Enum.CollisionFidelity.Default,
			RenderFidelity = Enum.RenderFidelity.Automatic,
			SplitApart = true, -- disconnected pieces become separate parts
		})
	end)
	if not ok or not results then
		return nil
	end
	for _, piece in results do
		if piece:IsA("BasePart") then
			piece.Anchored = wall.Anchored
			piece.Parent = wall.Parent
		end
	end
	wall:Destroy()
	return results
end

return carve
```

- `UnionAsync`, `IntersectAsync`, `SubtractAsync` return new unparented parts; `FragmentAsync(part, sites)`
  shatters a part (Voronoi) using points from `GenerateFragmentSites`; `SweepPartAsync` extrudes a part
  along CFrames; `CalculateConstraintsToPreserve` keeps welds/constraints when replacing parts.
- Operations are expensive: run on the server, rate-limit, and pool/clean up fragments.

## ProceduralModel (parameter-driven models)

`ProceduralModel` instances regenerate their contents from a **generator ModuleScript** exposing
`Attributes` (parameters) and `OnGenerate(params, targetContainer)`; works at edit time (undo/redo,
Team Create) and runtime. Generate from Studio, Assistant, or the Studio MCP (`generate_procedural_model`).
Creator Store procedural models are sandboxed automatically.

## Runtime meshes and images

`AssetService:CreateEditableMesh()` / `CreateEditableMeshAsync(content)` and `CreateEditableImage` enable
runtime geometry and pixel editing (deformable terrain chunks, painting, custom avatars). Published games
require the owner to be ID + 13+ verified and **Enable Mesh / Image APIs** in Creator Dashboard; strict
client memory budgets apply; only assets owned by/shared with the game owner can be loaded. Display via
`AssetService:CreateMeshPartAsync(Content.fromObject(editableMesh))`. For many vertices/faces use the
EditableMesh **batch APIs** and parallel queries (released for live games) instead of per-element calls.

## Effects

- `ParticleEmitter` (use `:Emit(n)` for bursts), `Beam` (between attachments; lasers, ropes), `Trail`
  (swords, projectiles), `Highlight` (outline/fill; limited count), `Explosion` (sets off physics —
  set `DestroyJointRadiusPercent = 0` and `BlastPressure = 0` for visual-only).
- Spawn cosmetic effects on clients; destroy or pool them (`Debris:AddItem(obj, seconds)` is fine).

## Related skills

`roblox-performance` (rendering cost, streaming), `roblox-architecture` (streaming settings),
`roblox-studio-mcp` (build in Studio through MCP), `roblox-physics` (constraints, destruction physics).


---
## Reference Module: `roblox-building`

# Roblox Building and Lighting

## Scope

World geometry, maps, props, generated or store assets, terrain, lighting, atmosphere or post-processing. Draw calls, triangle and memory budgets: `roblox-performance`; constraints, assemblies, rig joints in motion: `roblox-physics`; the full Studio MCP tool list and session rules: `roblox-studio-mcp`.

"Field case" = measured in one of the owner's projects; verify on your content.

## Traps (symptom -> cause -> fix)

- **Flicker where two faces meet** -> coplanar overlap; even 0.005 studs apart flickered (field case). Inset one face of each overlapping pair by about 0.01 studs; CSG cutters overshoot the cut surface by about 0.05 per side.
- **Hairline gaps between parts** -> arbitrary decimals (0.333, 1.17) compounding. Snap sizes and offsets to 0.125/0.25/0.5 and offset sub-parts from an anchor part's CFrame, never from guessed world coordinates.
- **Players walk through, get stuck in, or escape the map** -> visible mesh used as collision. `CollisionFidelity` is never 1:1 (`PreciseConvexDecomposition` is closest and costliest; `Box` is a bounding box, `Hull` fills cavities). On low-poly mesh maps set meshes `CanCollide`/`CanQuery` false and put invisible box/wedge Parts under anything sticking out 0.5 studs or more. Walk every gate on the path before handover.
- **Props slide off shelves or piles collapse seconds after play** -> anchored only the base (a quarter of a pile slid, field case). Anchor display props; record what each rests on (an attribute) so breaking the support can release them.
- **"No scripts" store pack ships scripts** -> descriptions aren't evidence (packs said "No scripts" and held 6-8 scripts plus audio, field case). Read the whole inserted hierarchy and the script flag before play; third-party models can carry backdoors. Paid or cross-owner assets: show creator, ID, price and rights and get consent before `insert_asset`. Store `ProceduralModel`s are inserted with their generator module sandboxed.
- **Gameplay mesh build fails ("EditableMesh budget is full")** -> static decor ate the per-device editable budget (eleven decor props broke a core action, field case). Upload meshes that never change; see §2.
- **Rotated model "didn't move"** -> `Model:GetBoundingBox` is oriented to the pivot. Measure world extents from part corners. `CFrame.Angles(0, t, 0).LookVector` = `(-sin t, 0, -cos t)`, so a -Z-front model faces +X at `t = -pi/2`.
- **Props float or sink on smooth terrain** -> raycasts miss terrain written the same frame, and the visible surface sat 1-1.5 studs above the written occupancy (field case). Wait a frame, place on a raycast hit, tilt to its normal.
- **Room burns white** -> lamp pools add up: 32 PointLights at Brightness 1.5 blew a room out; 0.25 with Range 16 read right (field case). Ported lamp data often lists several bulbs per fixture: merge bulbs within ~2 studs. Neon at ordinary bright colours blooms to near-white; keep hue with dark values (45,70,120).
- **Roofed interior turns blue or dark** -> `ClockTime` still tints fully roofed rooms (14.5 -> 17.4 turned one blue, field case). Leave it; tune `Ambient` and one `ColorCorrectionEffect`.
- **Metal and smooth surfaces look flat** -> `EnvironmentDiffuseScale` and `EnvironmentSpecularScale` default to 0 in the API. Raise them (specular makes smooth objects reflect the sky) and lower `Ambient`/`OutdoorAmbient` to match.
- **`ShadowSoftness` does nothing** -> it applies only with `LightingStyle = Realistic` and shadow-map-capable devices.
- **Effect missing in Studio or on phones** -> some post effects hide at lower quality levels. Preview at the lowest and highest Editor Quality Level (Studio Settings -> Rendering) before tuning; if raising quality shows more scene, check `StreamingTargetRadius` first.
- **Colour grading change ignored** -> only the most recently parented `ColorGradingEffect` under `Lighting` applies (ignored elsewhere); post effects under `Camera` show only to that player.

## Limits

| Thing | Value |
|---|---|
| Default avatar | ~5 studs tall, eye ~4.5; door 4x7, path 6+ |
| Light `Range` | clamped to 120 studs (`ExtendLightRangeTo120` is unused) |
| Draw distance at lowest quality | at least 500 studs |
| `EditableMesh` (growable) | 60,000 vertices, 20,000 triangles; a quad counts as 2 |
| Editable meshes per client | ~8 growable at once (field case); 300 fixed-size copies fit |
| `CreateMeshPartAsync` | ~44 ms per call regardless of size; collision rebuild 15-19 ms vs 0.5 ms visual (field case) |
| Mesh map groups | split any group over 20,000 triangles |
| Custom terrain slots | `SetMaterialSlot` 2-63 (0 Air, 1 Water) |

## 1. Studio MCP building workflow

Tool map: `roblox-studio-mcp`.

- Every `execute_luau` call is stateless: re-find the build root at the top of each call. Read positions and sizes back from Workspace; never take coordinates from chat history.
- Name the root, origin and dimensions; build one bounded phase at a time and read the target back (bounds, anchoring, collision) before the next. A timeout or `Unknown error` may have run: read back before retrying.
- Prefer `search_asset`/`insert_asset` for common props (store-asset trap above). Generators: `generate_procedural_model` (primitive-part props, buildings, blockouts; pass meaningful `partNames`; may auto-insert), `generate_mesh` (one textured mesh; bound size and triangles), `generate_material` (apply and read back the returned variant name), `generate_texture` (re-texture a selected mesh), `generate_scene` (fills a bounding box). If a job ID comes back, call `wait_job_finished` before dependent edits.
- Generated or inserted art is a candidate: look at it from top, bottom and the facing side; triangle counts don't show a wrong shape. Blank texture or invisible mesh: asset privacy grant (`roblox-studio-mcp`).
- Don't promise a runtime script can repair `MeshId` (not script-accessible) or `SurfaceAppearance` `ColorMap` (plugin-only); fix at import. `MaterialVariant.ColorMap` is also plugin-only: keep runtime texture ids in your own data.

## 2. EditableMesh and EditableImage (field-measured, Studio 2026-11)

- **A MeshPart built from an EditableMesh keeps referencing it.** After `editableMesh:Destroy()`, that MeshPart's mesh reads back 0 vertices. Destroy the mesh only after the MeshPart; displayed meshes keep counting against the budget.
- **Build growable, then copy fixed-size**: `CreateEditableMeshAsync(Content.fromObject(mesh), { FixedSize = true })`, then destroy the growable one. Fixed-size allows position/colour edits, not topology; `Clear()` throws on it. Many MeshParts can share one mesh (`CreateMeshPartAsync` twice or `:Clone()`).
- **`AddFace(v1, v2, v3[, v4])` takes separate IDs** since release 745 (was an array); quads reached live games in 2026-11. Use `BatchAdd(Enum.MeshAttribute.X, data)` and `BatchSetValues(ids, values)` for bulk edits; batching cuts call overhead, not limits. <!-- temporal: 2026-11 -->
- IDs are stable but unordered with holes: iterate `GetVertices()`/`GetFaces()`, never `1..count`. Re-derive collision once at the end of an edit, not per hit.
- `RaycastLocal(origin, direction)` uses the direction's length and hits back faces: start outside, keep hits whose face faces the ray.
- A MeshPart stretches its mesh to `Size`: after edits set `Size = mesh:GetSize()` and offset by `GetCenter()`. Centre fixed-size vertices on the part origin.
- `CreateMeshPartAsync` defaults to Plastic (grain over vertex colours): use `SmoothPlastic`. Runtime EditableMesh MeshParts cast no shadow in Studio even with `CastShadow = true`; check a live client.
- `AssetService:CreateDecalAsync` takes only `Content.fromObject(editableImage)` maps and returns an unparented Decal. `PromptCreatePlatformContentAsync(player, image, Enum.AssetType.Image)` (server) replaces the removed `PromptCreateAssetAsync`. <!-- temporal: 2026-11 -->
- Published games need a 13+ ID-verified creator and "Allow Mesh / Image APIs" on; editables don't replicate.

## 3. Lighting engine state (creator-docs, 2026-11)

- **`Lighting.Technology` is deprecated and not scriptable** (read and write locked; the Future/ShadowMap/Voxel/Compatibility enum remains). Its successors: `LightingStyle` (`Realistic` or `Soft`, the flat retro look) and `PrioritizeLightingQuality` (`true` keeps shadows and shaders up close as quality drops, `false` keeps view distance). The shadow path depends on both: `Soft` with `PrioritizeLightingQuality` uses shadow maps, not voxel lighting. API metadata lists both as script-writable while the light-sources guide says Properties window only: set them in Studio and test before switching at runtime. Check on a phone at low quality.
- **Atmosphere vs sky:** a low `Offset` lets the skybox show through objects and terrain; balance it against `Density`, which also hides the sky seen through geometry.
- **`ColorGradingEffect.TonemapperPreset`**: `Retro` mimics pre-2019 lighting and washes out light colours (field case); exposure changes did nothing while grading was on.
- **Decal/Texture emissive mask:** `EmissiveMaskContent`, `EmissiveStrength` (0 off, high values clamp to white) and `EmissiveTint` make a decal glow without a light. <!-- temporal: 2026-11 -->
- `Sky.SkyboxLf` faced +X and `SkyboxRt` -X in one project (field case): verify generated faces with a direction-grid debug render.
- `Expanded Terrain` (per place, off by default) gives up to 62 custom terrain materials through `Terrain:SetMaterialSlot`; a deleted in-use material paints terrain purple, and terrain thinner than 16 voxels can vanish on clients with a small streaming radius. <!-- temporal: 2026-11 -->


---
## Reference Module: `roblox-monetization`

# Roblox Monetization

## Scope

Purchases, receipts, prices, paid random items, purchase policy, platform payouts, and rewards for social actions (like, favourite, group). Durable idempotent grants: `roblox-data` §3/§4. Creating products and passes from an agent: `open_cloud_invoke` (`roblox-studio-mcp` §2). Spoofed purchase remotes: `roblox-security`.

Checked against the creator-docs mirror of 2026-11-25 unless marked "field".

## Traps (symptom -> cause -> fix)

- Prompt never completes, many failed attempts, no sales -> pass **off sale** (no price / sale not enabled), or the ID isn't this game's pass. Check `GetProductInfoAsync(id, Enum.InfoType.GamePass)` `IsForSale` and `PriceInRobux` (or Creator Hub > Passes > sales settings), put it on sale, and **hide or disable the Buy button** while `IsForSale` is false (§1).
- Works in Studio, fails live -> Studio's mocked purchases don't check that the pass belongs to the current game; live, prompting another game's pass fails even if you own both. The ID is the pass `TargetId`, not its asset ID or `ProductId` (§1).
- Free-trial players keep rewards -> since **2026-12-02** starting a trial fires `PromptGamePassPurchaseFinished` with success **true**, and `UserOwnsGamePassAsync` is true during the trial. Permanent grants (currency, items, saved flags) only when `GetPassOwnershipAsync(player, passId).Owned` is true (§1).
- Perk only after rejoin -> ownership checked once at `PlayerAdded`. Also apply on the server's `PromptGamePassPurchaseFinished`; the engine cache updates when it fires. An outside-the-game purchase mid-session can take several minutes to show (§1).
- Robux charged, nothing granted -> no `ProcessReceipt` (or bound handler) means receipts are **auto-acknowledged** and can't be recovered; returning `PurchaseGranted` before the grant is durable loses it on a crash. Grant from the receipt only, never from `PromptProductPurchaseFinished` (§2).
- Duplicate grants -> the same receipt can run on **two servers at once** (player joins a second server before the first returns), and a `PurchaseGranted` can fail to record, so it is delivered again. Key the grant on `PurchaseId` in one atomic save (`roblox-data` §3) (§2).
- Spin bought with Robux-bought gems/keys/tickets, or a sold luck potion/pity/rate-up -> **paid random item**: show every outcome with numerical odds before the spend (boosted odds live while a boost runs), and branch on `ArePaidRandomItemsRestricted` per player (§3).
- "Like / Favourite the game" reward ticks -> scripts **can't read** whether a player liked or favourited an experience. `AvatarEditorService:GetFavoriteAsync`/`PromptSetFavorite` take an `Enum.AvatarItemType` (Asset or Bundle) only. Only group membership is verifiable (server `Player:IsInGroupAsync`). Pay like/favourite as honour rewards once ever, or drop them (§5).
- Group joined but server still says no -> `IsInGroupAsync` caches per peer; `GroupService:PromptJoinAsync` clears the cache only on the **client** that showed it. Re-check on the server after a delay; don't treat the first negative as final (§5).
- "Premium Payouts" or engagement payouts -> deprecated **2025-07-24**, replaced by Creator Rewards; nothing to grant or process in game (§6).

## Limits

| Thing | Value |
|---|---|
| Free trial | one per player per pass, one active at a time, one session; continues if a system error ends it and they rejoin within 1 h; new passes default off |
| Robux transfer | 10-500 Robux per transaction; sender must be a Roblox Plus subscriber; game earns 10%, DevEx-eligible, no Roblox fee |
| `GetUsersPriceLevelsAsync` | 1-1000 (1000 = full price) |
| `GetPolicyInfoForPlayerAsync` | errors past 100 calls in flight; client can only query the local player |
| Creator Rewards | 5 Robux per Active Spender with 10+ min, if among their first 3 games that day; Audience Expansion 35% of first $100 over 60 days, needs avg 100+ DAU for 60 days; 60-day hold |
| DevEx | 0.0038 USD per Earned Robux (0.0035 before 2025-09-05); U.S. 18+ rate 0.0054 from 2026-06-08 |

## Review checklist (symptom -> check -> fix)

- Purchase audit -> grep the place for every `ProcessReceipt =` assignment (a later assignment silently replaces the earlier handler; the docs say set it once, in one server Script) and every product ID; one router keyed by product ID.
- Displayed odds -> generated from the server's weight table, sum to exactly 100% (or rounded with the docs' disclaimer); pity counters enforced on the server (field: several kits promised pity nothing enforced).
- Retired products -> developer products can't be deleted: set them off sale, never re-create one under the same name (field).
- Dev vs prod universe -> a developer product sells only in the universe that owns it; Managed Pricing was refused on a dev universe (`InvalidManagedPricing`), so prices there stay at list (field). One generated ID module per universe.
- Refunds -> Roblox revokes passes automatically; Developer Product benefits are yours to reverse, keyed on the transaction ID (Transaction Refunded webhook: `roblox-cloud` §2).

## 1. Passes and free trials

- Server: check `UserOwnsGamePassAsync` at join and on `PromptGamePassPurchaseFinished`; apply benefits from that live check, don't save them. A failed call is "unknown", never "doesn't own". After a purchase the player's first entry into a server always returns true.
- `GetPassOwnershipAsync(player, passId)`: `.Owned` = bought, `.Active` = bought or in trial (matches `UserOwnsGamePassAsync`), `StartTime`/`EndTime` while a trial runs. Client: local player only. Documented on the passes page, not yet in the class reference (2026-11-25).
- No event fires when a trial ends; ownership just returns false.
- Trials start only from the Shop's **Try** button (`MarketplaceService:OpenShop(player)`); no API starts one from your own UI (staff, free-trials thread, 2026-11-18).

```luau
local ok, info = pcall(MarketplaceService.GetPassOwnershipAsync, MarketplaceService, player, passId)
if not ok then return end -- unknown: retry later, grant nothing
if info.Owned then grantPermanent(player) end -- bought
if info.Active then applyLiveBenefit(player) end -- bought or trial; unsaved
```

## 2. Developer Product receipts

- `ProcessReceipt` has no time-based retry and no timeout: a `NotProcessedYet` receipt returns only on that player's next purchase or rejoin, in non-deterministic order, and only while they are on the server.
- `BindReceiptHandler(Enum.ReceiptType.DeveloperProduct, handler, filter?)` returns `Enum.ReceiptDecision` (`Processed`/`NotProcessedYet`), not `ProductPurchaseDecision`. A matching bound handler wins; unmatched receipts fall through to `ProcessReceipt`.
- Listed products also sell outside the game, so the buyer may join later. A product whose `ProcessReceipt` Roblox flags loses only outside-the-game sales until "Mark as fixed" (Creator Hub > Monetization > Shop).

## 3. Paid random items and PolicyService

- Paid random items: anything random bought with Robux directly or with currency bought with Robux (capsules, eggs, chests, random-duration potions, combination/synthesis, luck boosts, pity, rate-up). Free randomized rewards from play need no disclosure.
- Disclosure, before purchase: all outcomes and actual percentage odds summing to 100%. Too many to show: an "Info"/"Details" button; a bare (i) icon is **not** enough. If an outcome can be won only once, update the remaining odds for that player.
- `PolicyService:GetPolicyInfoForPlayerAsync(player)` (pcall). `ArePaidRandomItemsRestricted` true: apply one treatment on every purchase path: free earnable path, disclosed fixed sequence, direct purchase priced at expected value, hide the feature, block with a message, or move the player away. Odds alone don't satisfy it. If the lookup fails, refuse the paid path.
- `IsPaidItemTradingAllowed` false: no trading of paid items or paid random outcomes. `IsEligibleToPurchaseSubscription` / `IsEligibleToPurchaseCommerceProduct` gate those products.

## 4. Presentation rules (Roblox guidelines)

- Discounts must be genuine (not "on sale" forever at the same price) and fair (not so short that they pressure).
- Never claim low stock or limited time when untrue; never use a countdown that is inaccurate or restarts for the same item.
- Avoid pushy copy for minors ("GET IT NOW", "LAST CHANCE") -> "View Item", "See Price", "Open Shop".

## 5. Social rewards

- Like and favourite of an experience: no API reports either. Group: verify on the server with `Player:IsInGroupAsync(groupId)` (supersedes `IsInGroup`); `GroupService:PromptJoinAsync` returns `Enum.GroupMembershipStatus` on the client, which the server must not trust. Pay once ever, keyed in the save (`roblox-data` §4).
- Field: re-check a server negative with `GroupService:GetGroupsAsync(userId)` or after about a minute; gate social rewards on account age and rate-limit the claim remote.

## 6. Subscriptions, transfers, prices, platform payouts

- Subscriptions: `GetUserSubscriptionStatusAsync(player, id)` on the server; `IsSubscribed` is false while the first payment is **processing or failed** (not a cancellation); `IsRenewing` false is not loss of the paid term. Re-query on `Players.UserSubscriptionStatusChanged`.
- Robux transfers: server-only `PromptRobuxTransferAsync(sender, receiverUserId, amount)`; bind separate handlers for `RobuxTransferSender` and `RobuxTransferReceiver`, dedupe on `PurchaseId`, grant only after the receipt. Receipts arrive on whichever server the user is in, or on next join.
- Managed Pricing: prices change per region inside and outside the game; show prices from `GetProductInfoAsync` (`PriceInRobux`), test with the dynamic price check tool. Trades/gifts: `GetUsersPriceLevelsAsync` at join, never cached across sessions. Price tests: Roblox Experiments (`roblox-growth` §5).
- Creator Rewards' Audience Expansion attributes new/returning users via your **Share Link**, direct link, or name search.
- U.S. 18+ DevEx rate needs R15 (or custom nonhuman) characters 100% of active playtime: set Avatar Settings to **R15 Only**.


---
## Reference Module: `roblox-analytics`

# Roblox Analytics (AnalyticsService)

## Scope

`AnalyticsService` calls and the Economy, Funnel, Journeys and Explore (custom) dashboards they feed. Reading Creator Dashboard stats, experiments and Home signals: `roblox-growth`. Purchase grants: `roblox-monetization`. The built-in Studio MCP ships `rbx-instrument-analytics` to audit and add economy, funnel and custom events (`roblox-studio-mcp`).

Checked against the creator-docs mirror of 2026-11-25 unless marked "field".

## Traps and review checklist (symptom -> cause -> fix)

- Journeys page empty, or "will my funnel events show in Journeys?" -> **No.** Journeys records only `AnalyticsService:LogJourneyEvent(player, journeyName, nodeName, journeySessionId?, customFields?)` calls whose journey and node names **exactly match a published Journeys config** (Creator Hub > Analytics > Journeys, or Creator Config type `JourneysConfig`). Funnel and custom events never feed it. Configure the stages, then instrument every node from server code (§2). <!-- temporal: 2026-11 -->
- Nothing appears after a Studio test -> events are sent **only from the server in a published game**; calls from Studio or a LocalScript record nothing. Test on a live server and check **View Events** (Economy, Funnel and Custom pages, near real time); charts take about 24 h.
- Economy sink logged with a negative amount, or balance wrong -> `amount` is always **positive** (the flow type gives the direction; charts draw sinks negative); `endingBalance` must be `>= 0` and is the value the committed mutation **returned**. Recomputing it from `leaderstats`, which already shows the grant, double-counts (100 + 50 commits 150, logs 200) (field).
- Sixth currency missing -> docs conflict: the event-types table says 10 resource types, the `LogEconomyEvent` reference and Economy dashboard say **5**. Plan for 5; put variants in a custom field (`XP` + field `Class - Mage`, not `MageXP`).
- Breakdown shows "Other" -> limits are per experience: **8,000 unique combinations across all three custom fields combined**, 20 transaction types, 100 item SKUs; past that, values group as "Other". Never put UserIds, timestamps, GUIDs or raw scores in a field; bucket them.
- Recurring funnel (shop) shows one attempt per user -> `LogFunnelStepEvent` without a `funnelSessionId` ignores repeated steps, so a second shop visit never counts. Pass a GUID per attempt (or `<userId>-<itemId>` for upgrade paths). Only the **10 most recent** session ids per user per funnel are tracked; reusing an older one starts a new session (§1).
- Funnel shows zero -> a funnel starts only when its step 1 logs, and every step needs the same funnel name. Log step 1 at entry (`PlayerAdded` for onboarding).
- Funnel shows no drop-off or 100% at early steps -> logging step N **auto-completes all earlier steps**, so out-of-order or skipped steps hide the real drop. Log each step at the same point, once, after the player completes it; numbers start at 1 (max 100).
- Funnel split by platform or field looks wrong -> breakdowns use **only the first step's** player and field values, and the funnel belongs to the date the player entered. After editing steps, start the date range at the change date (§1).
- Analytics Query API breakdown on custom fields fails -> its dimensions are `CustomField1`..`CustomField3`, not the enum's `CustomField01`; map them explicitly (`roblox-cloud`).
- Kills, pickups, hits logged one call each -> the global rate limit is per minute and repeated funnel steps still count. Aggregate and send a value (`LogCustomEvent(player, "ZombieKilled", 10)`).

## Limits

| Limit | Value |
|---|---|
| Currencies | 5 per API reference (event-types table says 10) |
| Transaction types / item SKUs | 20 / 100, then "Other"; no SKU shows `N/A` |
| Funnel session ids remembered | 10 most recent per user per funnel |
| Journey stages / nodes per stage / name length | 2-10 (+ automatic `__entry__` stage 0) / 1-10 / 50 chars |
| Chart delay | about 24 h; View Events near real time |
| Event data on dashboard | rolls off 90 days after the last data received |
| Funnel and journey progress | expires after 180 days without events (user counts as new) |
| Journey cohort follow-up | 90 days after the selected range ends |

## 1. Recurring funnels

- A repeated step in the same session counts only its first instance.

```luau
-- Illustrative: one session id per checkout attempt, logged server-side after each step succeeds.
local sessionId = HttpService:GenerateGUID(false)
AnalyticsService:LogFunnelStepEvent(player, "ArmoryCheckout", sessionId, 1, "Opened Store")
-- later, same attempt:
AnalyticsService:LogFunnelStepEvent(player, "ArmoryCheckout", sessionId, 2, "Viewed Item")
```

## 2. Journeys (branching paths) <!-- temporal: 2026-11 -->

- A stage holds alternative nodes that mean equal progress (`ViewedSword` or `ViewedArmor`). Funnels fit strict ordered steps; Journeys fit branches that reconnect, shown as a Sankey chart with Sessions and Users views.
- You never pass a stage index: Roblox maps the node to its stage from the published config. A node not in the player's config version doesn't advance.
- Progress only moves forward: repeating a node or logging an earlier stage does nothing; jumping ahead records the stages in between as **skipped** (funnels mark them completed).
- Names: journey up to 50 chars of letters, digits, `.`, `-`, `_`, not starting with `_`; node names can't start with `__` or contain commas, quotes, apostrophes or line breaks, unique within a stage.
- Recurring journeys (shop visits) take a `journeySessionId` per attempt; one-time journeys omit it. Up to 3 custom fields.
- Publishing an edit makes a new version and **doesn't migrate** progress: users keep the version they first acquired, so the old paths persist; pick the version in the filter. Configs are processed daily, so several publishes in one day count as the last one.

## 3. Player segments <!-- temporal: 2026-11 -->

`AnalyticsService:GetPlayerSegmentsAsync(player)` (server only, yields, cached per player for the server session) returns coarse buckets: `EngagementLevel` (days played in the last 7, e.g. `High`), `UserAcquisitionSource` (e.g. `HomeRecommendation`, `Ads`, `Friends`), `UserNewReturningStatus`, `ExperienceActivationStatus`, `ActivePayerStatus` and more. It doesn't throw when data is missing: `HasData` is false and every field is `Unknown`, so handle `Unknown`. Field: index each field in its own `pcall`; one missing property errored and lost the rest.

## 4. A/B assignment hash (field)

Plain FNV-1a on a UserId is not random enough: its low bit depends only on how many odd digits the id has, and neighbouring ids shared an arm 88% of the time. Add a finalizer (murmur3 `fmix32`), mirror the same function offline, and check about 50% agreement between neighbouring ids before shipping.

```luau
-- Illustrative: FNV-1a over "testId:userId", then murmur3 fmix32.
local function mul32(a: number, b: number): number
	local aLo, aHi = a % 65536, a // 65536
	return (aLo * b + ((aHi * b) % 65536) * 65536) % 4294967296
end

local function armHash(testId: string, userId: number): number
	local s = testId .. ":" .. tostring(userId)
	local h = 2166136261
	for i = 1, #s do
		h = mul32(bit32.bxor(h, string.byte(s, i)), 16777619)
	end
	h = mul32(bit32.bxor(h, bit32.rshift(h, 16)), 0x85EBCA6B)
	h = mul32(bit32.bxor(h, bit32.rshift(h, 13)), 0xC2B2AE35)
	return bit32.bxor(h, bit32.rshift(h, 16))
end
-- Arm: armHash(testId, player.UserId) % 10000 < splitBasisPoints
```


---
## Reference Module: `roblox-growth`

# Roblox Growth

## Scope

Growth diagnosis (why a game isn't growing) and planning: ads, thumbnails, experiments and LiveOps. Event instrumentation: `roblox-analytics`. Products and purchase policy: `roblox-monetization`. Release gates and content ratings: `roblox-publish-checklist`.

Facts below were checked against the creator-docs on 2026-11-25 unless marked "field report" (operator experience, not platform rules).

## Traps (symptom -> cause -> fix)

- "All-ages game gets no kids" -> new all-ages games reach only age-checked 16+ users until **100 unique plays by highly engaged age-checked users within 60 days** (evaluated hourly; was 250 until Nov 2026). Track it in Creator Hub > game > Publish Settings > **Manage Audience**. Clearing it only widens the audience: ranking still runs on the §1 signals. **25** is a separate fee-refund number, not the gate (§2). <!-- temporal: 2026-11 -->
- "My ads boosted my Home ranking" / "ads hurt it" -> neither: Home ranking (RFY) uses only users acquired organically from Home recommendations; ads, search, friends and socials feed only retrieval. Ad traffic is a seed cohort, not a ranking fix (§1).
- Ad spend/impressions/clicks "not in any API" -> they are: Analytics Query API `SponsoredAdsClicks`, `SponsoredAdsImpressions`, `SponsoredAdsSpendUsd` (hourly or daily; `AdId` dimension). Plays, **CPP**, attributed earnings and ROAS are **only in Ads Manager** (§3). <!-- temporal: 2026-11 -->
- Own CPP (spend ÷ new joins) disagrees with Ads Manager -> Ads Manager divides spend by **attributed** plays only, and plays/earnings lag **up to 48 h**. Compare creatives per asset in Ads Manager after 48 h and after `LEARNING` ends, over the same dates (§3).
- "Make an ad video" -> ad creatives are 16:9 **images** (up to 10, evenly distributed; others auto-resized). A sponsored tile can show the game's own **preview video** instead, if the billing account allows it; you can't upload a campaign video. The trailer goes in Creator Dashboard > Configurations > Places > a place > **Videos** (reviewed; shown first on the detail page, can show on Home; 3 uploads/month, rejections count) (§3, §4).
- Home thumbnails "don't change anything" -> Home thumbnails are a **separate pool** (Home Page tab / Thumbnail Personalization API), not the detail-page images. Needs 2-5 active; judge each by **Qualified Play Through Rate**; personalization shifts impressions to each segment's winner by itself (§4).
- No Home impressions at all -> default thumbnail only (custom one required), **Exclude from recommendations** on (Home metrics read zero), or a reduced-exposure banner in the Creator Dashboard (§1).
- Impressions fell, game unchanged -> weekly/holiday seasonality, competitors improving, or Roblox exploring less-matched cohorts. A weak start carries no penalty: signals use a moving window (§1).
- A/B "winner" on day 2 -> Roblox Experiments run 14-60 days and are locked once started; read the full window. Experiment metrics are **cumulative** per player, dashboards **daily**: numbers won't match (§5).
- Tuning change never reached players -> a live Config key with the same name wins over the code default (`GetValue("x") or DEFAULT`). Diff live keys against code after each release (§5).
- Targeted experiment players "drop out" -> experiments started after **2026-11-17** treat targeting as an entry check (enrolled players stay); older ones re-check per session (§5).
- "Is my D1 / session time / PTR good?" -> Analytics Overview **benchmark scorecards**: similar-player games (else genre, else all), shown as the **P50-P90 band**, daily; overlay in Explore. Needs **100+ DAU**; below that there is no official benchmark, so compare against your own past builds. Benchmarks are not a ranking signal.
- New players land alone in a small game -> **Server Fill** (place settings) reserving social slots: with max 6 and most slots held for friends, a 1-player server reads full to strangers (field case: 93% solo at 5-7 CCU). Use the default or **Maximum** fill, or reserve fewer; change only that, then measure.

## Limits

| Thing | Value (2026-11) |
|---|---|
| Kids & Select gate | 100 highly engaged age-checked plays / 60 days |
| Publishing fee / expedited review | 1,000 R$ / 50,000 R$ (48 h review, restarts on resubmit) |
| First-play bounce buckets | < 60 s and 61-180 s (negative signal) |
| Playtime signal cap | 60 min per user, per game, per day |
| Experiments | 14-60 days; control + up to 2 variants (matchmaking: up to 3) |
| Ad creatives | up to 10 images per campaign, 16:9 (1920×1080 ideal); plays/earnings lag up to 48 h |
| Ad attribution | new users 30 days; resurrected (7+ days away) 7 days; recent (< 7 days) that session only |
| Home thumbnails | 2-5 active (API: up to 5), 1920×1080, < 3 MB |
| Events | 10 ongoing/upcoming; Trending: started ≤ 7 days ago + 1,000 RSVPs |
| Update announcement | 60 chars, once every 3 days |

## 1. Home recommendations (official)

- Two stages: **retrieval** needs only a very low number of plays from any source (why old games can regrow); **ranking** uses only RFY-acquired users. PTR and bounce count those users' **first session** only; D2-7 and D8-28 keep following them even via Continue.
- Most important signals: play through rate, first-play bounce, play days per user (D1, D2-7, D8-28), playtime per user. Next: intentional co-play days, qualified play sessions, spend days, Robux spent. Per-user averages, so small games aren't disadvantaged. D-windows count separately and combined; a strong D8-28 with weak D1/D2-7 is unlikely.
- Diagnose a drop: Analytics > Acquisition > **Home Recommendations**; check the first group of signals, then the second.
- Misleading metadata (title/thumbnail promising content the game lacks) and near-copies of existing games get reduced exposure; the Creator Dashboard banner updates daily. Appeal via Support > Discovery Content Quality.

## 2. Audience gate and fees (official, 2026-11)

<!-- temporal: 2026-11 -->
- All-ages publishing needs good standing, verification, 2FA, a content rating (Kids: Minimal/Mild; Select adds Moderate) and **either** a Roblox Plus/Premium subscription held 2 consecutive months **or** a refundable fee. The subscription is checked only at publish/update time.
- Highly engaged player: account tenure, playtime in your game, and a purchase **anywhere on Roblox** in the last 60 days plus time in your game in that window. No spend in your game needed; criteria "will evolve".
- Ads Manager objective **Qualify for Kids and Select** targets these players, costs more per play, stops at the threshold; give it its own budget.
- Fee refunds, docs disagree: publish page says the 1,000 R$ fee refunds after **25** highly engaged players for 60 days without moderation; Kids & Select FAQ says auto-refund **90 days after eligibility** (or after payment if never eligible). Expedited fee: withdrawable after 90 days in good standing with 25. No refund after permanent moderation. Quote both.

## 3. Ads (official unless marked)

<!-- temporal: 2026-11 -->
- Placement: Home and search. A sponsored tile and the RFY tile can both show to one user. Games resembling existing games (metadata and place files) aren't prioritized; campaigns may not work.
- Reporting: when All Users looks weak, check the Recent Users and Resurrected Users views.
- Campaigns can be created and read through the Ads API (Open Cloud) or the Studio MCP without an API key (scopes `ad.campaign:read`/`write`). Cost per click is only a proxy: `ENGAGEMENT`/`ROBUX_SPEND` objectives optimize after the click.
- Field reports: ad players are cold traffic (lower playtime and D1 than Home); spend sets speed, not ceiling. Until the gate clears, all-ages targeting wastes impressions on players who can't join. Delivery can shift the audience within an hour at the same spend, so compare builds within one CTR band. Community CTR "benchmarks" are folklore; compare your own creatives.

## 4. Thumbnails, icon, title (official unless marked)

- Home personalization: activate 2-5 accurate thumbnails; it explores, then gives each segment's winner more impressions while keeping some exploration. Stats show after a few hours: impressions, qualified plays, avg session time, **QPTR = qualified plays ÷ Home recommendation impressions**, winner. Keep several active; don't crown one.
- Test new thumbnails with a major update, then leave them until the next update. Creator Hub's Home Page tab also shows a wait-about-7-days-between-tests note (owner-observed, 2026-11, not in the docs).
- API: a new configuration deactivates the old one and **resets statistics**; updating the active one keeps them. `homepageThumbnailIds` are homepage thumbnail IDs, not image asset IDs.
- Keep essential text off the thumbnail's bottom edge (player count covers it).
- Detail-page video must be authentic gameplay. Xbox, PlayStation and VR don't show video thumbnails.
- Field reports: search every candidate title (an exact match of a big game sits under it and reads as a clone); a higher click rate with worse bounce is a loss.

## 5. Experiments and live config

- Load the Studio MCP's `rbx-configs-experimentation` skill for ConfigService, flags and A/B setup, and `rbx-instrument-analytics` for events; settings, products and passes go through `open_cloud_invoke` (`roblox-studio-mcp` §2).
- `ConfigService:GetConfigForPlayerAsync(player)` (not `GetConfigAsync`, which skips targeting); call `GetValue` as late as possible, since it enrolls the player. One active experiment per config key.
- Rollout % excludes players first; 50/50 inside a 40% rollout tests only 20%/20%. Prefer one variant and one control on a large rollout.
- Making a decision promotes the variant to the default config; in-game experiments auto-complete 14 days after the decision date.
- Low traffic: use the dashboard's minimum detectable effect; skip tests whose MDE exceeds any change you'd act on, and ship one change per build instead.

## 6. LiveOps (official unless marked)

- Four update types: content cadence, major updates, quality of life, bug fixes. Cadence releases: art-led, under 3 weeks of effort, every 2-4 weeks, not instantly consumable (progression, limited-time, season pass).
- Season pass: about one month, at least a week's rest between seasons, about ten tiers, auto-enroll, visible Season UI, worthwhile final reward.
- Events: give each its own thumbnail; joins carry the event ID in `GameJoinContext`. Off-Platform Featuring: submit ≥ 7 days before start. Notifications reach opted-in 13+ users; call `ExperienceNotificationService:CanPromptOptInAsync()` in a `pcall` before `PromptOptIn()`.


---
## Reference Module: `roblox-text`

# Roblox Text

## Scope

Any text players read or write: chat, filtering, player-written text (signs, pet names, boards, feedback boxes) and translation. Validating the remote that carries text: `roblox-networking`; abuse and admin paths: `roblox-security`; fonts, `TextScaled` and overflow: `roblox-ui`; erasure webhooks: `roblox-cloud`.

## Traps and review checklist (symptom -> cause -> fix)

### Filtering and player-written text

- **Ordinary words, names or numbers show as `####`** -> filtering depends on the viewer's age and settings. Text filtered for a broad or young audience (`GetNonChatStringForBroadcastAsync`, or a viewer on a young account) hashes harmless words. Expected, not a bug. Don't work around it. Use `GetNonChatStringForUserAsync(viewerId)` when only one player sees the text, and let players pick codes, numbers and names from lists your code controls (field correction 2026-11).
- **Filter call fails** -> it always yields and may throw. Don't retry: it retries internally. Show nothing or a placeholder, never the raw text. Filter once per submission, never on every keystroke.
- **Text arrives empty** -> `TextFilterResult:GetChatForUserAsync` is deprecated and returns `""`. Player-to-player messages go through `TextChatService`.
- **Raw player text saved** -> it is personal data. Key it by `UserId` so data store RTBF deletion templates or a Right to Erasure webhook can delete it. Roblox's daily RTBF message still makes you responsible for data outside those templates.

### Chat (`TextChatService`)

- **Game taken down, or text features limited** -> any surface where players can go back and forth in under 60 s is chat and must use `TextChatService`: radios, phones, DMs, admin chat, any text field. Editable text others see (signs, pet names, boards) is allowed only when it is filtered and limited to one submission per player per 60 s, and comments can't have replies. Under a temporary limit, over-limit text shows `⏱️⏱️⏱️` (§2).
- **Message doesn't reach some players, or chat is missing for some** -> parental controls, age checks and blocks stop delivery inside `TextChannel`s. Hide dead buttons with `CanUserChatAsync` (any user on the server; on the client, only the local player) and `CanUsersChatAsync` (server only). Both error if a user isn't in the server. For matchmaking groups, use `GetChatGroupsAsync` (§3).
- **Chat freezes** -> a callback yielded. `ShouldDeliverCallback`, `OnIncomingMessage`, `OnBubbleAdded` and `OnChatWindowAdded` must not yield, so cache attributes and positions first. `AddUserAsync` yields and can fail: call it outside callbacks and re-check state after it returns.
- **Admin command runs for anyone** -> `TextChatCommand.Triggered` fires on the sender's client and on the server, with unfiltered text. Authorize in the server handler and never show that text to others. The default `StartsWith` match makes `/e` match `/e dance` but not `/emote`.
- **Custom DM channel delivers between ineligible users** -> call `TextChannel:SetDirectChatRequester` on the server before adding users, and check pairs with `CanUsersDirectChatAsync` (server only).
- **Code reading message text gets `""` and a warning; chat wheel or keyword triggers break** -> platform-integrated chat is on (§4).

### Localization

- **Text not translated** -> check in order. `AutoLocalize` must be on for the object and its ancestors. **Use Translated Content** and the language must be enabled. Entries are case-sensitive (`hello` ≠ `Hello`). Automatic Text Capture (ATC) takes up to a few days. Studio capture (Localization Tools > Automatic Text Capture) adds strings in 1–2 min but must be switched on again each Studio session. ATC never captures `TextBox.Text` (only `PlaceholderText`), default leaderboards and chat, player-owned tools, text inside images, or badge and pass names from the platform: translate those in script.
- **Number or name glued into a string ("You have " .. n .. " coins")** -> each value becomes its own source string, and none of them ever matches. Use a parameterized entry (`{1}` or `{Player_Name}`) and `Translator:FormatByKey(key, args)`. One entry can't mix string and number parameters. `FormatByKey` throws when the key is missing or `args` doesn't match (array for numbered parameters, table for named ones), so pcall it.
- **Player names or player text get translated, or fill the table** -> set `AutoLocalize = false` on labels that show names or player input (the docs' own advice). ATC's automatic cleanup deletes stale auto-captured entries by default.
- **Scripted text stays in the old language after the player switches language in game** -> auto-translated UI updates by itself, but text you translated in script does not. Listen to `translator:GetPropertyChangedSignal("LocaleId")` and translate again.
- **Wrong locale** -> game content follows `Player.LocaleId` (account), not `LocalizationService.SystemLocaleId` (OS) or `RobloxLocaleId` (CoreGui). `GetTranslatorForPlayerAsync` yields until the cloud table loads and can error: pcall and cache it. `GetTranslatorForPlayer` is deprecated.
- **Translated text overflows UI** -> Studio Test > Player Emulator > Enable Test Profile: **Elongate** pads strings by a set %, **Pseudolocalize** marks translated text so untranslated text stands out. Fix layout in `roblox-ui`.
- **Auto-translation never fills an entry** -> it fills only blank, unlocked entries; a cleared entry counts as "don't translate". Quota counts characters per language ("hello" into 10 languages = 50).

## Limits

| Item | Value <!-- temporal: 2026-11 --> |
|---|---|
| Temporary text limit | at least 24 h, lifts only after a game update; can return |
| Custom presets | at most 12 per universe, 1 send per 10 s, labelled as system presets, filtered |
| Quick Words | up to 3 categories of 3–10 phrases, each under 25 chars, entered in English, reviewed |
| Platform-integrated chat | required for all games from May 2027 |

## 1. Which filter call

`TextService:FilterStringAsync(text, authorUserId)` on the server, once per submission. Player-to-player messages go through `TextChatService`, which filters per receiver.

## 2. Chat rules and enforcement

<!-- temporal: 2026-11 --> Chat must go through `TextChatService`, which applies privacy settings, age limits, filtering and abuse reports. When Roblox detects conversation outside `TextChatService`, it limits every feature that collects, filters and shows text to one submission per player per 60 s. You get a Creator Hub banner and an email to the owner. Find the surface players talk through, rate-limit or remove it, then publish. A Roblox weekly recap dated enforcement of the 60 s non-chat text rule from 2026-12-03 (https://devforum.roblox.com/t/weekly-recap-november-16%E2%80%9320-2026/4998199).

`TextChatService.ChatVersion` is deprecated in newly created places, where `TextChatService` is the only chat system; scripts can't change it. In old places, audit `Player.Chatted`, `SetExtraData` and chat modules.

## 3. Chat groups (server)

`TextChatService:GetChatGroupsAsync(players)` returns chat group IDs. Players who share an ID can text chat, based on age check and settings. Use it for matchmaking and teleports instead of N² `CanUsersChatAsync` calls. It needs **Chat & Voice Groups APIs** turned on in Experience Settings > Communication and works in Studio only in Team Test. Don't store the IDs after the player leaves.

## 4. Platform-integrated chat

<!-- temporal: 2026-11 --> Off until you turn it on. Required for all games from May 2027. `TextChatService.PlatformIntegratedChat` is `RobloxScriptSecurity`, so set it in Studio's Properties panel, not from a script. Set it back to Disabled at any time. When it is on:

- Message text is not available to any code. `TextChatMessage.Text`, `.Translation` and `.PrefixText` return `""` and log a warning. Those warnings are your migration list.
- Developer `OnIncomingMessage` callbacks are not invoked. Role prefixes and tags aren't supported yet, so the docs say to wait if you need them.
- Custom UIs use `TextChannelWindow`, one per `TextChannel` (set `Target`). It accepts only `UICorner`, `UIAspectRatioConstraint`, `UISizeConstraint` and scripts as children, and `ChatWindowConfiguration` doesn't style it. The Global channel can't be a target.
- Chat commands must be `TextChatCommand`s. Presets sent with `TextChannel:SendAsync()` are unsupported, so move them to Quick Words. Keyword triggers and "type the answer in chat" games need commands or a filtered submission box.
- Signs, boards and mail are unaffected and still follow the editable-text rules.


---
## Reference Module: `scenario-roblox-gameplay`

# Roblox gameplay systems (gameplay systems programmer)

Target line: Roblox Studio (October 2026 build) on macOS, driven through the scenario-roblox-expert
toolkit.

At expert level, a gameplay system is a pure rule tested in Lune, wired to the engine by one server
scheduler, and proven in a playtest with measured server cost. The core stance: the client sends
intent, the server decides every hit with a spatial query, and no number ships unmeasured. If a

proceed from tool schemas and flag the gap.

**REQUIRED BACKGROUND:** scenario-roblox-expert (channels, review loop, toolkit, current-Roblox
traps).

**Status (2026-10-19):** 23 live tests pass in Studio 0.743 (Edit probes, NPC bench, hunt, debug
drawings, combo, remote flood, car and its exit with the throttle held, movers, every doc snippet in
the playtest Server); 6 offline checks pass (23 Lune specs, luau-lsp on both type solvers over 15
kit files and 12 snippets). Not yet run: two-player combat (each test client opens a Studio window),
a touch device, a route through a pathfinding modifier and link.

## Stance (the expert delta)

1. **Intent up, hits decided on the server.** The client fires `Attack` with no arguments; the
   server picks the combo step from its own clock and queries a box in front of the root. Spatial
   queries replace `Touched` (Ludius, gmz904QpfxU 00:01:15): a client-owned part can fire `Touched`
   on the server anywhere (Network ownership doc). Validation and rate limits:
   scenario-roblox-networking.
2. **Know what a query skips.** Spherecast, Blockcast and Shapecast ignore parts they start inside
   (veraktt, GtqFcyFgIXQ 00:19:33). Check the start with an overlap query. A Shapecast's final
   position is `origin + direction.Unit * Distance`; `Position` is the contact point (Crusherfire,
   EIOwGMZYidw 00:07:12). Use `ExcludeInstances` or `IncludeInstances`, never
   `FilterDescendantsInstances`, and build the list per shot (BrawlDev, u6I17z6ggUg 00:28:41).
3. **Sweep, then move; step by dt.** Cast the whole step before committing it (veraktt 00:12:22).
   Trapezoid displacement makes the path independent of frame rate (BrawlDev, 0Dt-Ab8czPw 00:33:08);
   measured in Lune: 30, 60 and 240 Hz agree within 0.001 studs, Euler drifts 0.5.
4. **One scheduler for every NPC, measured at the target count.** One Heartbeat thinks one bucket
   per frame, one worker computes paths on a budget, perception is distance first and one raycast
   against static geometry [added]. Measured with 100 R15 NPCs: server 60 fps, frame p95 17.6 ms, AI
   0.14 ms per frame patrolling and 0.26 ms chasing; the physics step grew to 1.8 ms. Humanoid
   physics costs more than the brain, so measure at your count with the AgentKit `Stats`, and cut
   the per-Humanoid cost: unused states disabled, `BreakJointsOnDeath` false, no state machine on
   static NPCs, models pooled across waves ([P5](references/procedures.md)).
5. **Pin NPC roots to the server.** An unanchored NPC near a player is simulated, and movable, by
   that client (measured: an unpinned NPC 6 studs away belonged to the player);
   `SetNetworkOwner(nil)` after parenting (Network ownership doc). Purely decorative crowds can run
   as client Humanoids fed by one attribute per NPC every 5 s (Suphi Kaner, JyMxrcqEzu8 00:13:50).
6. **The brain is data with hysteresis.** States with `onEnter`, `onStay`, `onExit` and transitions
   as a list (Miller, Roblox Learn, nlVpAZEkxgo 00:00:57). Enter Attack at 5 studs, leave above 6.5,
   give up 4 s after losing sight [added]. Pathfinding success is `pcall` AND `Status == Success`
   (BrawlDev, ckA4fVkAjIA 00:15:48); recompute on `Blocked` only when the index is at or after the
   next waypoint (Pathfinding doc). Re-issue `MoveTo`, because it gives up after 8 s. Price routes
   in one `Costs` table (materials, `PathfindingModifier` and `PathfindingLink` labels) instead of
   special-case code; compute only on the ground, in a loaded world, under 3,000 studs; a failed
   move snaps to that waypoint, never the goal ([P12](references/procedures.md)).
7. **Stun cancels pending hits.** A hit victim's queued swing is dropped and its requests refused
   for a bounded stun (ArTheDev, Aoc9HkGHu_8 00:02:57). One hit per character per swing, never per
   limb (Ludius 00:04:06). Knock a Humanoid back with a `LinearVelocity` held 0.2 s: one
   `ApplyImpulse` moved a standing dummy 1.2 studs, the `LinearVelocity` 10.5 [measured].
8. **Cars are constraints plus ownership.** Per wheel one CylindricalConstraint and one
   SpringConstraint on the same attachments, upper limit below 0 (Suphi Kaner, FVOowr2DXbM
   00:10:19). The driver owns the car while seated (Network ownership doc) and the server keeps a
   speed check; competitive racing goes to Server Authority. Check the steer sign live: this kit's
   first build turned left on D. Keep the center of mass low: dense low chassis, light body, seat
   low and central (FVOowr2DXbM 00:54:05). On exit, release the motors, give loose parts the same
   owner, leave through the highest exit point ([P9, P14](references/procedures.md)).

## Establish first

- NPC count, and whether NPCs deal or take damage (server) or only decorate (client crowd).
- Hit model: melee box, hitscan ray, or projectile with travel time and drop (Weapons kit doc).
- Competitive or casual: competitive movement and vehicles go to Server Authority
  (scenario-roblox-networking).
- Platforms: phones are the most common device, so every combat action gets a key, a gamepad button
  and an on-screen touch button bound through `InputBinding.UIButton`
  ([P7](references/procedures.md)).

Defaults when unanswered: NPCs on the server, 6 buckets, 30 paths per second; melee box 5 by 5 by 5
studs at 3.5 studs; a 0.25-stud sphere sweep for projectiles; the car numbers below.

## Procedure

Full code and test results: [procedures.md](references/procedures.md). Modules:
[scripts/agentkit/gameplay/](scripts/agentkit/gameplay/); Python:
[scripts/rbx_gameplay.py](scripts/rbx_gameplay.py).

1. **Install.** Goal: kit, boot scripts and Input Action instances in the open place. How:
   `rbx_gameplay.install(studio)` writes `Source` in Edit (P1). GATE: the playtest Server sees the
   hook and remotes; the Client sees `GameplayInputs.Combat.Attack`; no boot error in the console.
2. **Probe the queries.** Goal: facts for this build. How: the Edit probes (P2). GATE: Spherecast
   from inside returns the far part; Shapecast distance within 0.05 studs of the expected travel.
3. **Brain in Lune.** Goal: a readable, tested decision table. How: `StateMachine` plus `NpcBrain`
   (P4). GATE: `lune run lune_unit.luau` passes.
4. **Crowd and cost.** Goal: a known server cost. How: `NpcService` and the bench (P5). GATE: 0 of
   100 roots client-owned; server fps and p95 recorded at each count; budget agreed with
   scenario-roblox-performance.
5. **Hunt.** Goal: perception, path and melee together. How: `walk_to` drives the player in sight,
   then behind a wall (P6); path failure rules and route pricing (P12). GATE: the NPC reaches the
   player behind the wall and lands a hit; capture.
6. **Combat.** Goal: a combo that resists spam and stun. How: Input Action, intent remote, `Combo`
   and `Hitbox.box` (P7); projectiles with `Projectile` (P8). GATE: two front dummies at 58 health,
   the one behind untouched; under spam, no accepted swing closer than 0.24 s to the previous one; a
   0.2-stud wall stops every projectile. `user_keyboard_input` delivers presses 0.13 to 0.20 s apart
   whatever the waits: flood tests fire the remote from a client script (P7).
7. **Vehicle.** Goal: drives, steers, stays upright. How: `Car.build`, `Car.serve`, `Car.controller`
   (P9). GATE: driver owns the chassis; W for 3 s moves it forward more than 30 studs; W plus D
   turns right more than 20 degrees; `UpVector.Y` stays above 0.8; ownership returns to automatic on
   exit; leaving with the throttle held stops the car (P14); capture before and after.
8. **Audit and review.** How: `GameplayAudit` plus the lead's `Audit` (P3), the
   [critique](references/critique.md), one contact sheet. GATE: 0 errors.

## Numbers

| Value                             | Default                                                                       | Relative to                                                                       |
| --------------------------------- | ----------------------------------------------------------------------------- | --------------------------------------------------------------------------------- |
| Think rate                        | 10 per NPC per second                                                         | 6 buckets at 60 fps                                                               |
| Path budget                       | 30 per second                                                                 | whole server                                                                      |
| Detect, attack, leave range       | 60, 5, 6.5 studs                                                              | target root; chase range 1.5 times detect                                         |
| Lose sight                        | 4 s                                                                           | last time seen                                                                    |
| Humanoid `MoveTo` timeout         | 8 s                                                                           | re-issue every think                                                              |
| Path limits                       | 3,000 studs, 20,000 nodes; both fail as a bad `Status`                        | start to goal (P12)                                                               |
| Route costs                       | 1 default, 20 to 1,000 last resort, `math.huge` never                         | `Costs` keys: materials, modifier and link labels (P12)                           |
| Touch button                      | 72 px, bottom right, clear of jump                                            | shown only while `PreferredInput` is Touch; layout check: scenario-roblox-ui (P7) |
| Combo damage                      | 10, 12, 20                                                                    | steps 1 to 3                                                                      |
| Combo gaps                        | 0.30, 0.30, 0.45 s with 0.8 tolerance                                         | previous accepted swing                                                           |
| Finisher knockback                | `LinearVelocity` 45 studs/s for 0.2 s, `MaxForce` mass times gravity times 20 | away from the attacker                                                            |
| Chain window, finisher lock, stun | 0.9, 0.6, 0.35 s                                                              | last swing or hit                                                                 |
| Cast reach                        | 1,024 studs (shape casts), 15,000 (ray)                                       | per call                                                                          |
| Suspension                        | Stiffness 3500, Damping 200, FreeLength 2.8                                   | Suphi Kaner                                                                       |
| Slide limits                      | upper -1, lower -2                                                            | along Attachment0 X (up)                                                          |
| Drive                             | `MaxSpeed / radius`, torque 5000, idle 2000                                   | rear wheels                                                                       |
| Steer                             | 30 degrees over 0.4 s                                                         | front body attachments                                                            |
| Car speed check                   | 1.5 times `MaxSpeed`, twice in 1 s                                            | server, while a driver owns it                                                    |
| 100 NPCs, measured                | 60 fps, p95 17.6 ms, heartbeat 0.27 ms, physics 1.8 ms, 21.5 kbps sent        | patrolling, server, Studio 0.743                                                  |
| One path, measured                | 65 ms wall time (yields), 0 failures                                          | `ComputeAsync`, open baseplate                                                    |
| Casts, measured                   | Spherecast 0.46, Raycast 0.30 microseconds                                    | 50 studs, small include list                                                      |
| Car, measured                     | 177.9 studs in 3 s, top 51.0 studs/s; 112 degrees in 2.5 s                    | W, then W plus D                                                                  |

## Quality gates

- Measurable: Lune specs; `rbx_check` 0 errors; `GameplayAudit` 0 errors; `NpcService.stats()`
  (states, client-owned roots, AI ms, paths); AgentKit `Stats` in the Server; dummy health and hit
  counts; car samples (distance, heading, `UpVector.Y`).
- Visual: captures of the crowd, the hunt behind the wall, dummies after the finisher, the car
  before and after a drive, read through `rbx_review.contact_sheet` (1,600 px or less). Turn on
  Navigation mesh or Network owners in Visualization Options, and draw waypoints and query boxes
  with `DebugDraw` adornments, depth-tested so captures show them (P13).
- Key tests record client input and rerun when it differs from the keys sent (P7).

## Common mistakes

| Mistake                                       | Symptom                                      | Fix                                                  |
| --------------------------------------------- | -------------------------------------------- | ---------------------------------------------------- |
| `Touched` deals damage                        | hits through walls, exploit damage           | box query on the server                              |
| One result per limb                           | 3 to 5 hits per swing                        | key results by character model                       |
| Projectile starts inside a wall               | shot passes through                          | overlap query before the first sweep                 |
| Teleport by `Position` per frame              | tunneling at speed                           | sweep, then move                                     |
| `FilterDescendantsInstances`                  | superseded API in new code                   | `ExcludeInstances`, `IncludeInstances`               |
| Debug parts queryable                         | casts stop at your own markers               | `CanQuery` false (Crusherfire 00:10:42)              |
| `MoveToFinished:Wait()`                       | NPC freezes after 8 s                        | re-issue `MoveTo`; handle `reached == false`         |
| Path computed mid-air or before the map loads | bad `Status`, NPC stands still               | wait for `FloorMaterial`, gate on load (P12)         |
| Snap to the goal after a failed move          | NPCs pop through walls                       | snap to that waypoint (P12)                          |
| Hazards avoided in code                       | brittle special cases                        | modifier label priced in `Costs` (P12)               |
| Every Humanoid fully enabled                  | physics step grows per NPC                   | trim states, pool, no state machine when static (P5) |
| `ComputeAsync` without `pcall`                | script dies on a bad path                    | `pcall` plus `Status`                                |
| NPC root unpinned                             | the nearest client moves NPCs                | `SetNetworkOwner(nil)`                               |
| One loop per NPC                              | cost grows with scripts                      | one scheduler, buckets                               |
| BodyVelocity                                  | deprecated mover                             | LinearVelocity, VectorForce, AlignPosition           |
| Constraint without `Attachment0`              | nothing moves, no error                      | GameplayAudit `constraint-no-attachment`             |
| Suspension upper limit 0                      | spring bottoms out, car bounces              | upper -1                                             |
| Reading `Throttle`                            | no analog gamepad or touch                   | `ThrottleFloat`, `SteerFloat`                        |
| Passenger owns the car                        | lag for the driver                           | reassign on `Occupant` change                        |
| One fixed exit side                           | a flipped car drops the player under the map | highest exit point (P14)                             |
| Motor values left on exit                     | the empty car drives on                      | release the motors on exit (P14)                     |
| Keyboard-only combat                          | phones cannot attack                         | touch `UIButton` binding (P7)                        |

## Handoffs

- Receives from scenario-roblox-architecture: the RoundMachine round loop, the Binder for tagged
  weapons and hazards, the DamageService slot.
- Delivers to scenario-roblox-networking: hitbox, projectile and ability rules to validate
  (`HitCheck` with rewind), the car speed flag for the suspicion score, Server Authority settings.
- Delivers to scenario-roblox-animation: NPC `State` and `Action` attributes and combo steps to
  drive tracks; under Server Authority, no cached tracks.
- Delivers to scenario-roblox-vfx-audio: hit position, normal and step for impact effects.
- Delivers to scenario-roblox-ui: the `GameplayInputs` contexts and actions for prompts and
  remapping.
- Delivers to scenario-roblox-performance: the NPC bench numbers and budgets.
- Shares with scenario-roblox-luau: fixed-step code (`BindToSimulation`) and Deferred event rules.

## Current Roblox notes

- `RaycastParams` and `OverlapParams`: `ExcludeInstances` and `IncludeInstances` supersede
  `FilterDescendantsInstances` and `FilterType` (2026-04-07). `RaycastParams.Margin` and
  `SizeGradient` are in the reference, but setting either raises "not enabled yet" in 0.743 (P2):
  keep `Spherecast` for thick rays.
- Collision groups live on `workspace` (`RegisterCollisionGroup`, `CollisionGroupSetCollidable`);
  the `PhysicsService` methods are deprecated.
- `PathfindingService:CreatePath` plus `Path:ComputeAsync`; `FindPathAsync` and
  `ComputeRawPathAsync` are deprecated. PathfindingModifier and PathfindingLink need no beta.
- `RunService:BindToSimulation` is documented as needing `Workspace.UseFixedSimulation`. In 0.743 it
  ran in Edit and Play on a place that never set it (P11); scripts cannot read the property from the
  Studio MCP context, so set it explicitly in the Rojo project.
- Creator Store models are sandboxed (2026-05-13): vendor libraries such as FastCast as source.

## References

- [references/expert-notes.md](references/expert-notes.md): principles by expert, with timestamps.
- [references/procedures.md](references/procedures.md): P1 to P14 with full code and test results.
- [references/critique.md](references/critique.md): the self-review rubric.
- [references/gui-paths.md](references/gui-paths.md): Studio menus and the scripted substitutes.
- [references/sources.md](references/sources.md): every source and the live measurement setup.
- [scripts/rbx_gameplay.py](scripts/rbx_gameplay.py): install, fixtures, hook, keyboard sequences,
  audits.
- [scripts/agentkit/gameplay/](scripts/agentkit/gameplay/): the Luau modules and Lune runners.


---
## Reference Module: `scenario-roblox-architecture`

# Roblox architecture (gameplay programmer and architect)

Target: Roblox Studio (October 2026 build) on macOS, driven through the scenario-roblox-expert
toolkit.

Expert architecture on Roblox means placement and RunContext decide what runs where, one entry
script per side boots every module in two phases, server modules own the truth that attributes
mirror, and tags bind behavior to instances with an owner for every connection. This skill carries
those rules from the sources, corrected by live tests in Studio 0.743, plus a tested arena core
(round loop, teams, maps, HUD, shop, sword) and the tools that build and audit it. If a sibling

from tool schemas and flag the gap.

**REQUIRED BACKGROUND:** scenario-roblox-expert (channels, review loop, toolkit, current-Roblox
traps).

**Status (2026-10-19):** 14 live tests pass in Studio 0.743; 8 offline checks pass (18 Lune unit
tests, luau-lsp on both type solvers over code, fixtures and snippets, StyLua, selene).

## Stance (the expert delta)

1. **Pin placement and RunContext: one entry Script per side.** Use one Script with RunContext
   Server in ServerScriptService and one with RunContext Client in ReplicatedStorage (Roblox docs,
   Script locations; Ludius, n8IDTRW1EfM [00:01:34]; Leif, F3ASTJuO82A [00:03:18]). Everything else
   is a ModuleScript.
   - A Client Script in StarterPlayerScripts ran twice (live), with a "non-legacy RunContext"
     warning in Output.
   - Rojo 7.7.1 turns `.client.luau` into a LocalScript unless the project sets
     `"emitLegacyScripts": false` (verified). A LocalScript in ReplicatedStorage never runs.
2. **Boot in two phases through one loader.** GetDescendants order is undefined, so no module may
   call another while loading (Suphi Kaner, YsXijBUUmmM [00:04:22]). Init sets up its own state and
   never yields; Start may yield and call others (Leif [00:02:25]; docs, `start()` on every module).
   [`Loader.luau`](scripts/agentkit/architecture/Loader.luau) adds what the sources skip [added]:
   - an explicit order, then the rest sorted by path; duplicate names fail (Suphi [00:01:50]);
   - one pcall per module, so one broken service does not stop the others;
   - an Init that yields is reported as an error;
   - a frozen registry and a boot report written as attributes.
3. **Server modules own the truth; attributes mirror it; UI owns nothing.** A state service never
   requires its GUI; the GUI calls the service and listens (MrAsync [00:25:46 to 00:31:11]). Publish
   shared state as attributes on a Configuration that clients observe (Crusherfire, 6Q_p2ObUXSo
   [00:07:06]). Mirror absolute server times (`EndsAt`) so clients count down without a timer remote
   [added]. A property or attribute change and a remote are not ordered relative to each other
   (docs, Attributes; Server Authority): put the state in the remote payload, or publish it only as
   attributes and re-render on each change.
4. **Bind behavior by tag, filtered by ancestor.** One module drives every tagged instance instead
   of a script per instance (B Ricey, Vi2FckNJv9w [00:02:44]; GnomeCode, UsPYgIW3rv8 [00:01:38];
   docs). Two traps the sources miss [added]:
   - A tagged template in ServerStorage is in GetTagged too: bind only under chosen ancestors.
   - Moving a tagged part from ServerStorage back to Workspace fired no InstanceAdded (live): watch
     AncestryChanged.

   [`Binder.luau`](scripts/agentkit/architecture/Binder.luau) does both, connects the signals before
   GetTagged, and runs the cleanup that setup returns.

5. **Every connection has an owner with a lifetime.** Wire cleanup to the owner that dies with it,
   for example a per-tycoon Trove instead of the player's (Crusherfire, 0moy04A9vFg [00:16:38]). Add
   to the cleanup object at creation (B Ricey, 2Msrw5w5cTs [00:09:27]). Set
   Workspace.PlayerCharacterDestroyBehavior to Enabled (Crusherfire, YWyJHwynM1M [00:12:34]). Under
   Deferred signals a Destroying handler runs after the destroy (Crusherfire, xz_G2n1Q8-U
   [00:12:45]). Live, the handler had not run before the yield and then read Parent nil: capture
   state before removal; removal handlers only clear tables. A listener connected inside another
   handler misses the fire already queued, and nested fires run breadth-first (Crusherfire [00:03:19
   to 00:08:52]; live): connect every listener in Init.
   - Screens have a lifetime too: each spawn recopies StarterGui into PlayerGui, except direct
     children with ResetOnSpawn false; a Folder cancels false (docs, On-screen UI containers).
     Players die every round, so the HUD and shop use false (GnomeCode, oEWoyT-GBZY [00:14:38]) and
     their run-once controllers keep valid references (live).
6. **Server code and round content never sit in a replicated container.** Exploiters can read
   ReplicatedStorage (Leif [00:01:00]; Crusherfire, 6Q_p2ObUXSo [00:09:13]). Maps stay in
   ServerStorage until needed, which cuts join traffic (docs, Data model). Clone one into Workspace
   per round and destroy it after (GnomeCode [00:11:03 to 00:13:51], who keeps them in
   ReplicatedStorage). Crusherfire relocates server modules from a system folder to
   ServerScriptService at start (6Q_p2ObUXSo [00:09:47]). Require siblings by relative path so a
   system can move (Crusherfire [00:23:46]).
7. **The client asks; remotes are made in code.** Never create remotes by hand in Explorer (Leif,
   F3ASTJuO82A [00:04:28]). The client asks "can I build here?" and the server decides (Leif
   [00:05:39]). Check on the client to save bandwidth and again on the server (MrAsync [00:16:37]).
8. **Pick the framework by team, not taste.** Knit-style frameworks decide for you, and everything
   depends on one service (B Ricey, MyK4o2pIpQw [00:17:58]); the 2025 sources build small loaders
   (Ludius, Leif, Crusherfire). Solo or small team: this loader, Signal and a cleanup module; an
   existing Knit codebase: keep it and add the audit [added]. A class only for several stateful
   instances (B Ricey [00:07:10]); a service is a singleton table (Leif [00:02:00]).

## Establish first

- Session shape: round-based, persistent world or hub; player count; teams.
- New place or existing code: Rojo or Script Sync repository, Studio-only, or an existing framework
  to keep.
- Team size and whether systems are shared across places (Roblox Packages for your own systems,
  Wally for third-party code).
- Server Authority (`AuthorityMode = Server`): it forces Deferred signals and replicates only the
  first 64 attributes per instance.
- StreamingEnabled, on in new places (these tests ran with it off): clients wait for streamed parts.

Defaults: Rojo project with `emitLegacyScripts` false, the arena skeleton below, Deferred signals,
PlayerCharacterDestroyBehavior Enabled, `--!strict`.

## Procedure

Setup: `import rbx_architecture as A` (it puts the lead's scripts on `sys.path`). Full code and
recorded results are in [`references/procedures.md`](references/procedures.md).

1. **Scaffold.** `A.scaffold(dest, name, fixtures=False)` copies the arena skeleton plus Loader and
   Binder, writes the Rojo project and builds the place through `rbx_env.new_place`. **GATE:**
   `A.place_facts(place)` shows Server and Client RunContexts, SignalBehavior Deferred and
   PlayerCharacterDestroyBehavior Enabled; `A.check(dest)` returns 0 errors on both type solvers.
2. **Map the modules.** Write the module map before code. Dependencies point from services to shared
   modules, never from a service to UI or from replicated code to the server.

   | Module                          | Side   | Owns                                                         |
   | ------------------------------- | ------ | ------------------------------------------------------------ |
   | PlayerService                   | server | per-player and per-character tables, cleared on leave        |
   | TeamService                     | server | team assignment and alive teams                              |
   | RoundService                    | server | the RoundMachine state, `StateChanged`, the GameState mirror |
   | WeaponService                   | server | swords by tag: give, take, re-give on respawn                |
   | MapService                      | server | one map clone per round, rotation, pads, hazards by tag      |
   | DamageService, ShopService      | server | handed to scenario-roblox-gameplay and scenario-roblox-data  |
   | RoundMachine, Config, Signal    | shared | pure logic, constants, signals (run in Lune)                 |
   | RoundController, ShopController | client | HUD and shop, wired once, ResetOnSpawn false                 |

   **GATE:** `A.audit_file(place)` reports 0 errors and 0 warnings, no require cycle and 0
   unresolved requires.

3. **Boot.** Each entry script calls
   `Loader.boot(Loader.ordered(folder, order), {publish = script})`. **GATE:** in a playtest,
   `A.boot_report(pt)` shows BootOk true, BootErrors 0 and BootCount 1 on both sides, with every
   `init:` before every `start:`. The console has no "required recursively" and no `[Loader]` line.
4. **State and mirrors.** RoundService writes `EndsAt`, `Winner`, then `RoundState`; controllers
   re-render on every attribute change. `Test_*` attributes on GameState shorten the loop in Studio
   only. **GATE:** server state, client mirror and HUD text agree; capture the HUD, run
   `image_checks` and open the image.
5. **Tags and lifetimes.** Bind tagged instances with `Binder.bind(tag, setup, {ancestors = ...})`.
   Clear player tables on PlayerRemoving and character tables on CharacterRemoving. Re-give round
   items on CharacterAdded, because a respawn empties the Backpack. MapService clones the map at
   Intermission and destroys it on the way to Lobby. **GATE:** five respawns mid-round leave one
   tracked character and one bound sword on the map. After a respawn, the HUD and shop are the same
   instances. In Lobby, Workspace holds 0 maps and 0 bound hazards, the instance count is back
   within 10, and frames meet the gate across a map load.
6. **Observe and iterate live.** Open the place once with `rbx_env.open_place` inside
   `rbx_env.place_slot()`. After each edit, push sources with `A.sync_sources(studio, dest)` instead
   of reopening. **GATE:** `A.run(s, "return ArchAudit.all(game)", kit=["ArchAudit"])` matches the
   offline tally, and `tests/code/scenario-roblox-architecture/run_live.py` exits 0.

## Numbers

| Value                                        | Number                                                                                            | Relative to                                             |
| -------------------------------------------- | ------------------------------------------------------------------------------------------------- | ------------------------------------------------------- |
| Player latency                               | 100 to 300 ms                                                                                     | docs, Client-server runtime                             |
| Studio playtest latency                      | 0 ms; simulate 50 to 150 ms each way                                                              | docs; Studio Settings, Network, or `settings().Network` |
| Module size smell                            | 500+ lines                                                                                        | MrAsync [00:20:54]; ArchAudit `module-size`             |
| Replicated attributes under Server Authority | first 64 per instance; names and strings up to 50 characters                                      | docs, Server Authority                                  |
| Boot, measured                               | server 5 services 1.56 to 2.52 ms; client 2 controllers 0.40 to 1.08 ms                           | live, Studio 0.743                                      |
| Client order, measured                       | ReplicatedFirst ran 35 to 36 ms before client Main; `IsLoaded` false, then true; no character yet | live                                                    |
| Five respawns mid-round                      | instances +3 or -3 (about 46,150); 1 character, 1 bound sword                                     | live, 6 runs                                            |
| Arena defaults                               | 2 players, 15 s intermission, 120 s round, 5 s ending, 0.25 s tick                                | [added]                                                 |
| Frame gate                                   | p95 at most 20 ms, worst at most 33.3 ms at 60 fps (1.2 x and 2 x the budget)                     | scenario-roblox-expert                                  |
| Map cycle, measured                          | Server p95 17.3 ms, worst 17.5 to 20.0 ms across a clone; Lobby instance delta 0                  | live, 3 runs                                            |

## Quality gates

- **Measurable:**
  - ArchAudit: 0 errors and 0 warnings outside fixtures; AgentKit `Audit.all(game)` has 0 errors.
  - Boot report on both sides: BootOk, BootErrors 0, BootCount 1.
  - Console: no "required recursively", "not a valid member", `[Loader]` or "non-legacy RunContext"
    lines.
  - Lifetimes: `Characters` equals the player count after respawns; in Lobby, 0 maps and 0 bound
    hazards, and the instance count is back within 10; Server and Client frames meet the gate.
  - `run_live.py` exits 0; the Lune unit tests pass; luau-lsp has 0 errors on both solvers
    (`A.check`); StyLua and selene are clean.
- **Visual:** a capture during a round shows the HUD with the mirrored state; `image_checks` raises
  no flag and you open the image. A human reviewer gets an Explorer capture.

## Common mistakes

| Mistake                                                                | Symptom                                      | Fix                                                                                      |
| ---------------------------------------------------------------------- | -------------------------------------------- | ---------------------------------------------------------------------------------------- |
| Client Script in StarterPlayerScripts                                  | runs twice; Studio warns in Output           | move the entry Script to ReplicatedStorage, or use a LocalScript in StarterPlayerScripts |
| Rojo default `emitLegacyScripts`                                       | client entry in ReplicatedStorage never runs | set `"emitLegacyScripts": false`                                                         |
| `require` of a live service from `execute_luau`                        | fresh copy: fields nil, state empty          | read the module's Studio-only attributes                                                 |
| Tagged template in ServerStorage                                       | template gets behavior                       | `ancestors` filter                                                                       |
| Reparent within the DataModel                                          | behavior missing after moving back           | AncestryChanged watch (Binder)                                                           |
| Round items given once                                                 | sword gone after respawn                     | re-give on CharacterAdded during the round                                               |
| Reading Parent in Destroying or CharacterRemoving                      | nil under Deferred                           | capture state before destroy                                                             |
| Listener connected inside a handler                                    | misses the fire already queued               | connect in Init, before anything fires                                                   |
| `SetAttribute`, then `FireAllClients`; the handler reads the attribute | can read the old value on live servers       | send the state in the payload                                                            |
| Maps in ReplicatedStorage or Workspace                                 | every client downloads every map at join     | ServerStorage, one clone per round (`maps-replicated`)                                   |
| Run-once controller holding a ScreenGui with ResetOnSpawn true         | HUD gone after the first death               | ResetOnSpawn false                                                                       |
| ResetOnSpawn false on a ScreenGui inside a Folder                      | rebuilt at every respawn anyway              | direct child of StarterGui (`reset-ignored-nested`)                                      |
| `_G` registry, duplicate module names                                  | silent overwrite                             | Loader registry; `ordered` errors on duplicates                                          |
| Package with AutoUpdate off                                            | copies never update                          | AutoUpdate on (Roblox Learn, AzKZy2BqIh8 [00:09:55])                                     |

## Handoffs

- **Receives from:** scenario-roblox-expert (brief, toolkit, place slot); local Blender and
  scenario-game-assets (models that arrive as tagged templates in ServerStorage).
- **Delivers to:** scenario-roblox-networking (service layout, remote module slot),
  scenario-roblox-data (DataService boot slot, PlayerRemoving hooks), scenario-roblox-gameplay (hits
  and damage inside Binder setups), scenario-roblox-ui (controllers on GameState, the shop screen),
  scenario-roblox-luau (types, Signal, deferred events), scenario-roblox-tooling (Rojo project, CI),
  scenario-roblox-performance (leaks, streaming), scenario-roblox-animation (character scripts).
- **Form:** the Rojo `src/` tree, the module map, the ArchAudit report and `results.json`.

## Current Roblox notes

- Rojo 7.7.1 drops `"Position"` on a Part with exit 0 and leaves it at the origin: write a 12-number
  `"CFrame"` (verified).
- Rojo 7.7.1 builds Script Sync's `.local.luau` and `.legacy.luau` as ModuleScripts named `X.local`
  and `X.legacy` (verified): do not mix the two suffix schemes.
- require-by-string: `./`, `../`, `@self` and `@game`; special handling of `Init` modules is gone
  (version deltas row 23).
- SignalBehavior: new templates and Server Authority use Deferred; `Default` still maps to Immediate
  in older places. `workspace.SignalBehavior` failed with "not a valid member" from `execute_luau`
  (live): read it in Properties or from the file with Lune.
- PlayerCharacterDestroyBehavior is NotScriptable: set it in Properties or in the Rojo project.
- `CollectionService:CreateCollection` is documented, but in Studio 0.743 it errored "Collections
  are not enabled" (live). Use tags and Binder.
- Next Gen Studio UI is the default: menu paths in
  [`references/gui-paths.md`](references/gui-paths.md).
- Creator Store assets cannot `require(assetId)`: vendor the code.

## References

- [`references/expert-notes.md`](references/expert-notes.md): principles by expert with timestamps,
  and live corrections.
- [`references/procedures.md`](references/procedures.md): every procedure with full code, its test
  and the recorded result.
- [`references/critique.md`](references/critique.md): the self-review rubric.
- [`references/project-setup.md`](references/project-setup.md): client start, StreamingEnabled,
  Packages and team tools, two-client tests.
- [`references/gui-paths.md`](references/gui-paths.md): Studio menus and panels for the same steps.
- [`references/sources.md`](references/sources.md): every source with URL and best timestamps.
- [`scripts/rbx_architecture.py`](scripts/rbx_architecture.py): scaffold, audit, place facts, sync,
  boot report.
- [`scripts/agentkit/architecture/`](scripts/agentkit/architecture/): Loader, Binder, ArchAudit and
  the Lune runners.
- [`scripts/templates/arena/`](scripts/templates/arena/): the tested arena core and its audit
  fixtures.


---
## Reference Module: `scenario-roblox-data`

# Roblox Data and Backend

Roblox Studio (October 2026 build) on macOS, driven through the scenario-roblox-expert toolkit.

Expert level here means the data layer stays correct when a server crashes, a write fails after it
landed, or two servers want the same player. Prove those cases against a simulated multi-server
backend before any published test, because an unpublished place cannot reach DataStores at all.

unattended, proceed from tool schemas and flag the gap.

**REQUIRED BACKGROUND:** scenario-roblox-expert (channels, review loop, toolkit, current-Roblox
traps).

## Stance (the expert delta)

1. **Session locks stop duplication, UpdateAsync alone does not.** One ProfileStore profile per
   player holds the lock (loleris, ProfileStore docs). `UpdateAsync` is safer than `SetAsync` only
   when the transform reads the old value (Suphi Kaner, 00:04:43).
2. **A failed write may have landed.** Read with `UseCache = false` before redoing it (Roblox best
   practices). Put an operation id inside the value so a repeat is a no-op [added]. With 30% of
   writes failing after they landed, naive retries stored 39 for 30 operations in the mock run.
3. **Retries on one key stay in order.** A late retry of an old value overwrites newer data (Roblox
   best practices). `KeyQueue` serializes per key.
4. **A purchase is granted once and confirmed saved.** Log each `PurchaseId` in the profile. Return
   `PurchaseGranted` only when `LastSavedData` holds it (Rileybytes, 00:29:08; Roblox purchasing
   doc). Every other path returns `NotProcessedYet`.
5. **Migrate before `Reconcile`.** `Reconcile` copies the template's `SchemaVersion` into old data,
   and the migration is skipped [added, proven against the real ProfileStore].
6. **Old servers never save newer data.** During an update, old and new servers run side by side.
   Refuse a higher `SchemaVersion`, release the lock untouched, and kick [added]. Publish every
   place of a multi-place game together (CJ_Oyer, 00:27:33).
7. **Two profiles never save atomically.** Editing both without a yield protects memory only
   (loleris). Escrow both sides, then let one trade-log record decide [added]. Without escrow a
   crash between the two saves duplicated a Shield and lost a Sword.
8. **Test against an injected store.** Write the data code so `DataStoreService` can be swapped for
   `MockDataStore` and run several simulated servers with the unmodified ProfileStore [added].

## Establish first

- **Published, and Studio API access on?** Unpublished: every DataStore call throws, so test with
  mocks. Published with access on: Studio writes live keys, so use a separate test experience
  (Roblox docs) or `ProfileStore.Mock`.
- **What persists where.** Player state goes in one profile. Leaderboards use an `OrderedDataStore`.
  Matchmaking and short-lived shared state use MemoryStore. Announcements use MessagingService.
- **Trading, Developer Products, multi-place?** Each adds a stage below.
- **Peak CCU, players per server, profile size.** Feed `rbx_data.budget`.
- **Data already live?** Then keys and store names are frozen; every change becomes a migration
  step.

Defaults: ProfileStore at the pinned commit, store `PlayerData`, key `Player_<UserId>`, a
`SchemaVersion` field, a 100-entry `PurchaseIds` log.

## Procedure

Modules live in `scripts/agentkit/data/` and have no requires. Inline them with
`rbx_data.run(studio, code, dm, data=[...])`, or build them into a place with
`rbx_data.build_place(dir)`. Full code and results: [procedures.md](references/procedures.md).

1. **Probe the environment.** Goal: know which services answer here. How:
   `rbx_data.probe_services(studio, "Edit")`, then `"Server"` in a playtest. GATE: the error texts
   are recorded, and the store choice (real or mock) follows from them.
2. **Design the schema.** Goal: a profile that saves as-is and grows safely. How:
   `DataCheck.report(template)` and a maxed sample, `DataCheck.key(key, {userId})`. GATE: zero error
   findings, size under 25% of 4,194,304 characters, and a JSON round trip equal to the input.
3. **Plan the budget.** Goal: no throttling at peak. How:
   `rbx_data.budget(players, ccu, kb, saves_per_min)`. GATE: `ok` is true at peak CCU, and the
   per-key writes per minute cover autosave plus purchases.
4. **Wire sessions.** Goal: one owner per profile. How: `PlayerData` runs `StartSessionAsync` with
   `Cancel`, kicks on nil, then `AddUserId`, migrate, `Reconcile`, a kick on `OnSessionEnd`, and
   `EndSession` on leave. GATE: the `sessions` suite passes, and a playtest shows the profile loaded
   with `DataStoreState` "NoAccess".

```lua
local Players = game:GetService("Players")
local ServerStorage = game:GetService("ServerStorage")
local ProfileStore = require(ServerStorage.Packages.ProfileStore)
local PlayerData = require(ServerStorage.DataKit.PlayerData)
local Migrate = require(ServerStorage.DataKit.Migrate)

local data = PlayerData.new({
	ProfileStore = ProfileStore,
	Players = Players,
	storeName = "PlayerData",
	template = { SchemaVersion = 2, Coins = 0, Inventory = {}, PurchaseIds = {} },
	migrate = Migrate.new({
		latest = 2,
		steps = {
			-- v1 kept owned items as an array of names; v2 counts them by id.
			[2] = function(d: any)
				d.Inventory = d.Inventory or {}
				for _, item in ipairs(d.Items or {}) do
					d.Inventory[item] = (d.Inventory[item] or 0) + 1
				end
				d.Items = nil
			end,
		},
	}),
})
data:Start()
```

5. **Version the schema.** Goal: old data upgrades once. How: `Migrate.new{latest, steps}`, one
   fixture per old version. GATE: the `schema` suite passes, including the Reconcile trap and the
   "newer" refusal.
6. **Grant purchases.** Goal: exactly one grant per `PurchaseId`. How:
   `Receipts.new{getProfile, isPresent, handlers}`; assign `ProcessReceipt` in one script. GATE: the
   `receipts` suite passes with ghost writes, crashes and server changes.
7. **Raw stores.** Goal: leaderboards, counters and logs that survive retries. How:
   `KeyQueue.new(store)` with an op id in the value and a `verify` function. GATE: the `keyqueue`
   suite passes.
8. **Trades.** Goal: no item created or lost by a crash. How: `Trade.paidTradingAllowed` for both
   players (PolicyService `IsPaidItemTradingAllowed`, fail closed),
   `Trade.new{log = KeyQueue.new(tradeLogStore)}`, `trade:Recover(profile)` in `onLoaded`. GATE: the
   `trade` suite passes at every crash stage.
9. **Teleports.** Goal: parties arrive together. How: `SafeTeleport.new{TeleportService}`,
   `TeleportParty` for groups. GATE: the `teleport` suite passes against the fake service; a real
   teleport needs a published experience.
10. **Audit.** Goal: no known mistake left in the code. How: `DataAudit.place(game)` in Edit, or
    `rbx_data.py audit place.rbxl` offline. GATE: zero error findings outside test fixtures.
11. **Operate.** Rollbacks with `PlayerData:Restore` (ProfileStore `VersionQuery`), final edits in
    `OnLastSave`, RTBF templates with `rbx_data.rtbf_config`: procedures 13 to 15.
12. **Prove and report.** Run the offline suites, then the same suites in Studio Edit through
    `rbx_run`, then the playtest checks. List what still needs a published place.

## Numbers

| Value                                                                | Relative to                                                    |
| -------------------------------------------------------------------- | -------------------------------------------------------------- |
| Server read or write: 60 + 40 x players per minute                   | Per server, default, tunable                                   |
| Experience read 300 + 40 x CCU, write 300 + 20 x CCU per minute      | Whole experience, shared with Open Cloud                       |
| `UpdateAsync`, so every ProfileStore save, spends 1 read and 1 write | Both budgets                                                   |
| Per key: write 4 MB per minute, read 25 MB per minute                | Rounded up to whole KB per request                             |
| Value 4,194,304 characters; key, name, scope 50                      | Per key                                                        |
| Queue of 30 per request type, then errors 301 to 306                 | Per server                                                     |
| GetAsync cache 4 s                                                   | Per data store instance                                        |
| One version kept per key per UTC hour, 30 days after overwrite       | Per key                                                        |
| Storage 500 MB + 1 MB x lifetime users                               | Compressed latest versions                                     |
| ProfileStore autosave 300 s, steal 40 s, assume dead 630 s           | Pinned source; assume dead compares `os.time()` across servers |
| ProfileStore first retry 5 s, then every 10 s                        | While another server holds the lock                            |
| Profile load over 5 s                                                | Treat as a bug (loleris)                                       |
| BindToClose budget 30 s                                              | Per server shutdown                                            |
| MessagingService message 1 kB                                        | Per publish                                                    |

## Quality gates

- `run_offline.sh`: all Lune suites pass, rbx_check reports zero errors in kit, place and snippets.
- `run_live.py`: the same suites pass in Studio Edit, and the playtest checks pass.
- `DataAudit`: zero error findings outside fixtures.
- Console: one "[ProfileStore]: Roblox API services unavailable" line in an unpublished playtest,
  and no save errors.
- Published test experience (later): two real servers hand a player over in under 5 s.

## Common mistakes

| Mistake                                                          | Symptom                                       | Fix                                            |
| ---------------------------------------------------------------- | --------------------------------------------- | ---------------------------------------------- |
| `SetAsync` on `PlayerRemoving`, no lock                          | Rollbacks, duplicated items after server hops | ProfileStore through `PlayerData`              |
| Key from `player.Name`                                           | Data lost after a rename                      | `Player_<UserId>`                              |
| `Reconcile` before migration                                     | Old fields stranded, new fields empty         | Migrate first                                  |
| Retry by recalling the same write                                | Counters too high                             | Op id in the value, `KeyQueue`                 |
| `PurchaseGranted` before the save                                | Paid but not granted after a crash            | `Receipts`                                     |
| Handler that yields                                              | Grant applied twice                           | Handlers run on a copy and must not yield      |
| Two profile saves as a trade                                     | Items duplicated or lost                      | `Trade` with escrow                            |
| `GetDataStore` outside pcall                                     | Script errors at startup in Studio            | Probe inside pcall, then fall back to the mock |
| Awaiting MessagingService in an unpublished playtest             | Thread hangs                                  | Call it in `task.spawn`                        |
| Retrying a teleport with `ShouldReserveServer`                   | Party split across servers                    | Reserve once, reuse the access code            |
| Editing a ModuleScript's Source in Edit, then requiring it again | The old code keeps running                    | Replace the module with a Clone first          |

## Handoffs

- From scenario-roblox-architecture: where the data service lives and how systems read it.
- From scenario-roblox-monetization: product ids and amounts. Back: the `Receipts` handler table.
- From scenario-roblox-networking: validated trade and shop requests. Back: `Trade` and inventory
  calls.
- To scenario-roblox-ui and scenario-roblox-gameplay: values exposed as Attributes or signals, never
  raw profiles.
- To scenario-roblox-performance: shutdown timing and update publishing.
- To scenario-roblox-tooling: the Lune suites for CI.
- To scenario-roblox-luau: types for the template.

## Current Roblox notes

- DataStore limits became experience-wide on 2026-07-29; old answers quote 60 + 10 x players and a 6
  s cooldown, both gone.
- Storage limits are enforced from 2026-04-09.
- `HttpService:JSONEncode` encodes NaN and infinity as tagged objects since 2026-03-10, and drops
  sparse and mixed entries silently (live test).
- ProfileService is unsupported; use ProfileStore. DataStore2 is legacy.
- `ReserveServerAsync` replaces `ReserveServer`.
- Studio API access: File > Experience Settings > Security > Enable Studio Access to API Services,
  published games only.
- Studio budgets do not follow the server formulas: a one-player playtest read 585.

## References

- [references/expert-notes.md](references/expert-notes.md): principles by expert, with timestamps.
- [references/procedures.md](references/procedures.md): full procedures, test paths, results.
- [references/critique.md](references/critique.md): rubric for judging a data layer.
- [references/gui-paths.md](references/gui-paths.md): Studio and Creator Hub paths for the same
  work.
- [references/sources.md](references/sources.md): every source with links.
- [scripts/rbx_data.py](scripts/rbx_data.py): budget, ProfileStore fetch, place build, probe, audit.
- [scripts/agentkit/data/](scripts/agentkit/data/): MockDataStore, ServerSim, DataCheck, Migrate,
  KeyQueue, Receipts, Trade, PlayerData, SafeTeleport, DataAudit.


---
## Reference Module: `scenario-roblox-networking`

# Roblox Networking and Security

Target: Roblox Studio (October 2026 build) on macOS, driven through the scenario-roblox-expert
toolkit.

Expert level here means every client-triggerable action is attacker input: the server owns state,
checks each call in a fixed order, and proves it by firing hostile arguments from a playtest client.
Detection supplements validation, and visible consequences come late, from varied signals.

unattended, proceed from tool schemas and flag the gap.

**REQUIRED BACKGROUND:** scenario-roblox-expert (channels, review loop, toolkit, current-Roblox
traps).

## Stance (the expert delta)

1. **Remotes carry intent, never results.** The client names an item, and the server prices it. A
   weapon reports origin and hit point, never the victim or the damage (Creator Docs, client-server
   boundary; GnomeCode).
2. **Check in a fixed order: rate, then arguments, then context.** The docs list context, type,
   value and rate; running the rate limit first is cheapest [added]. NaN passes
   `typeof(v) == "number"` and fails every comparison, so use `math.isfinite` (Creator Docs; Suphi
   Kaner). Live, NaN and infinity payloads through a handler that only range-checked set an IntValue
   balance to -9223372036854775808.
3. **An Instance argument is a claim.** Check `typeof` and `IsDescendantOf(expectedFolder)`: a table
   can mimic an Instance, and a client can replay a destroyed pickup it still references (Creator
   Docs; Suphi Kaner).
4. **Every client-triggerable surface is a remote.** ProximityPrompt checks distance on `Triggered`
   only and ignores `Enabled`. ClickDetector has no server checks. `Touched` reports the client's
   physics (Creator Docs; Suphi Kaner).
5. **Movement: Server Authority for new competitive games, a server MoveGuard for existing casual
   places.** The deciding condition is genre plus whether you can adopt fixed simulation,
   InputActions and streaming (Creator Docs; Jason Knight, Roblox). Server Authority does not stop
   ESP, aimbots or camera abuse (ev1).
6. **Validate hits against what the attacker saw.** Roblox has no built-in lag compensation (ev1).
   Rewind server-recorded positions over `[now - min(ping + 0.1, 0.4), now]` [added], or use a cone
   of about 10 degrees (ev1). Obstruction uses static geometry only (Creator Docs).
7. **Consequences climb a ladder and arrive late.** Keep a decaying suspicion score, require two
   distinct reasons before enforcement, and delay visible action randomly by 20 to 90 s [added
   numbers]. Honeypot remotes and direction honeypots are high-confidence signals (Creator Docs,
   server-side detection). For movement, rubber-band instead of kicking, because lag causes false
   positives (GnomeCode).
8. **UnreliableRemoteEvent only for frequent cosmetic data under 1,000 bytes.** The cap is 1,000
   bytes (Creator Docs); the 900 figure in a 2025 Roblox Learn video is outdated, and live a
   980-byte random buffer arrived while 1,000 was dropped. Both remote types need identical
   validation.

## Establish first

- `Workspace.AuthorityMode`: Automatic means client-owned characters (MoveGuard applies); Server
  means the engine simulates them. `rbx_net.audit_place(place)` reads all six settings offline.
- Stakes: competitive or casual, live or prototype. A prototype can defer honeypots and the ladder,
  never validation.
- Remote inventory: name, direction, frequency, payload size, and what server value each handler
  writes.
- Interactive surface: prompts, ClickDetectors, DragDetectors, `Touched` pickups, and whether their
  parents are unanchored.
- Enforcement policy: kick, `Players:BanAsync`, or mitigation only; who handles appeals
  (`Net.reset`).
- Defaults when unanswered: every remote through `Net.bind`, one honeypot, `Net.serverOnly` on
  server-to-client remotes, enforcement as a dry run during tests.

## Procedure

Run each stage through the toolkit; full code and test results are in
[procedures.md](references/procedures.md). Status: 24 live tests pass in Studio 0.743 (arena rerun
and Server Authority place on 2026-10-19). Keep `NetKit` (`Guard`, `RateLimit`, `Suspicion`, `Net`,
`HitCheck`, `MoveGuard`) as ModuleScripts under one server folder. `rbx_net.kit_tree(project_dir)`
gives the Rojo fragment for a test place; in a user's repository, `rbx_net.vendor_kit(repo, dest)`
copies the modules in and returns paths inside it.

1. **Audit.** Goal: a list of every remote, handler and interactive instance with findings. How:
   `rbx_net.audit_place(place)` offline (Lune), then
   `rbx_net.run(studio, "return NetAudit.run(game, Audit)", kit=["NetAudit"], lead_kit=["Audit"])`
   in Edit. GATE: zero errors; every warning fixed or justified; live tally equals offline tally.
2. **Validate and limit.** Goal: no handler runs on bad arguments or at flood rates. How:
   `Net.bind(remote, {args = {Guard...}, limit = {capacity, perSecond}, handler = fn})` for every
   client-to-server remote; idempotent handlers on the server clock. GATE: the audit shows no
   `handler-unvalidated`, `nan-unsafe`, `trusted-value` or `no-rate-limit` finding.
3. **Hits.** Goal: claims checked against history. How: a 1 s `HitCheck.History` per target pushed
   every Heartbeat, `HitCheck.melee` and `HitCheck.ranged` with `ExcludeInstances` or
   `IncludeInstances` for static walls. GATE: out-of-reach, fake-origin, through-wall and offset
   shots rejected; valid shots hit.
4. **Movement.** Goal: speed and teleport hacks neutralized without false positives. How: Server
   Authority (Rojo writes the settings, stage P11), or `MoveGuard.start` with
   `MoveGuard.grace(player, s)` before every server teleport; `enforce = false` only logs, then
   measures from where the character stands. GATE: honest walk 0 flags; client teleport and local
   WalkSpeed changes rubber-banded (live: WalkSpeed 80 for 2.5 s netted 12.6 studs on the server).
   Under Server Authority, live: W held 2 s moved the server character 32.4 studs, a client teleport
   0, local WalkSpeed 80 then W 32.0.
5. **Ownership and surfaces.** Goal: no client-owned part decides an outcome. How:
   `SetNetworkOwner(nil)` on unanchored pickups, NPC roots and prompt parents; `Net.prompt`
   re-checks distance, state and rate; a distance check in `MouseClick`; `Net.touch` for `Touched`
   pickups (toucher, `CanTouch`, distance, MoveGuard reach, shared limiter). GATE: a client CFrame
   write moves nothing on the server.
6. **Exploit tests from the Client.** Goal: proof, not intent. How: in a `Playtest`,
   `rbx_net.fuzz(pt, path, gap=...)`, a same-frame spam, a honeypot fire, then `rbx_net.net_log(pt)`
   in the Server data model. Include a deliberately vulnerable remote as a negative control. GATE:
   balances and health unchanged, `ok_<Remote>` equals the valid-case count, no server script error,
   the negative control pays out. A `Touched` pickup has no remote: use `exploit_case` with a client
   teleport onto the part, then a `Net.touch` part and a bare `Touched` part side by side (P6).
7. **Detection and consequences.** Goal: high-confidence signals, delayed action. How:
   `Net.init({enforce = ..., enforceDelay = {20, 90}})`, `Net.honeypot`, `Net.serverOnly`. GATE: one
   honeypot fire reaches `enforce` with a scheduled delay; a flood alone stays below `restrict`.
8. **Latency.** Goal: valid play survives real ping. How: `rbx_net.set_latency(studio, 100, 100)` in
   Edit before Play, last-moment swings at a moving target. GATE: rewind hit rate at least 0.8. Live
   at 202 ms ping: rewind 13 of 13, no rewind 0 of 13 (three runs). Trigger the swings close to
   reach plus slack: with 0.2 s of margin left, the no-rewind rate swung from 31 to 92 percent
   between runs.
9. **Bandwidth.** Goal: small, on-change traffic. How: `rbx_net.payload_probe` before choosing
   unreliable delivery; pack with `buffer`; sequence numbers on streams. GATE: payloads measured
   under the cap; stream accepted count equals sent.

## Numbers

| Value                   | Relative to                                                             | Source                                                                                      |
| ----------------------- | ----------------------------------------------------------------------- | ------------------------------------------------------------------------------------------- |
| 1,000 bytes             | UnreliableRemoteEvent payload after compression; a lone buffer fits 996 | Docs; live: random 980 arrived, 1,000 "went over by: 4 bytes"                               |
| About 500 per second    | Client-to-server requests per client, per remote type                   | RemoteEvent reference; not observed in a Studio playtest (live: 1,000 arrived within 0.5 s) |
| Burst 5, 1 per 2 s      | Docs token bucket sample `TokenBucket.new(5, 10)`                       | Docs                                                                                        |
| 50 dropped calls in 1 s | Flood flag threshold, once per window                                   | [added]                                                                                     |
| WalkSpeed + 5 studs/s   | MoveGuard allowed XZ speed, dt clamp 0.01 s                             | Suphi Kaner                                                                                 |
| 6 studs, leak 0.5/s     | MoveGuard burst bucket                                                  | [added]                                                                                     |
| 0.1 s interp, 0.4 s cap | Rewind window `[now - min(ping + 0.1, 0.4), now]`                       | [added]                                                                                     |
| About 10 degrees        | Hit plausibility cone                                                   | ev1                                                                                         |
| 1, 3, 6, 10             | Suspicion levels log, mitigate, restrict, enforce; half-life 120 s      | [added]                                                                                     |
| 20 to 90 s              | Random delay before visible enforcement                                 | [added]                                                                                     |
| 64, 50 chars            | Replicated attributes per predicted instance; name and string length    | Docs                                                                                        |
| 0.5 percent             | Highest scripted packet loss (`5` reads back `0.5`)                     | live                                                                                        |
| 50 KB/s                 | Roblox's send and receive target per client (Stewiepfing aims for 25)   | Stewiepfing                                                                                 |

## Quality gates

Measurable:

- Audit: zero errors; every warning resolved or written down with a reason.
- Fuzz: every hostile case lands in `args_<Remote>` or `rate_<Remote>`; balances, health and pickups
  unchanged.
- Spam: 1,000 same-frame reward fires grant once; purchases never exceed the bucket.
- Hits, movement, ownership, prompts: verdict counters match the test cases (procedures P4 to P6).
- Console during the fuzz: no `ServerScriptService.<script>:<line>` error from your handlers.
- Latency: hit rate at 100 ms each way within 0.2 of the baseline.
- Types: zero errors on both Luau solvers, `luau-lsp analyze` with and without
  `--flag:LuauSolverV2=true`, with a sourcemap built by `rojo sourcemap --include-non-scripts`
  (scenario-roblox-tooling gate).

Visual:

- A client capture during play with no flags from `rbx_review.image_checks`.
- For Server Authority, the visualizer under simulated latency (GUI only,
  [gui-paths.md](references/gui-paths.md)).

Score the result with [critique.md](references/critique.md) before calling it done.

## Common mistakes

| Mistake                                                            | Symptom                                    | Fix                                                            |
| ------------------------------------------------------------------ | ------------------------------------------ | -------------------------------------------------------------- |
| Range check without `math.isfinite`                                | Balance becomes NaN or INT64_MIN           | `Guard.num`, `Guard.int`, `Guard.vec3`                         |
| Client sends price, damage or amount                               | Free items, infinite money                 | Client names the item; server looks it up                      |
| Debounce as the only pickup guard                                  | Duplicated pickups from replays            | `Guard.inst(folder)`, destroy on grant                         |
| Rate limit on the client only                                      | Remote spam still lands                    | Server bucket per UserId, cleared on PlayerRemoving            |
| Kick on one movement flag                                          | Laggy players kicked                       | Rubber-band, score, two reasons, delay                         |
| No grace on server teleports                                       | Your own teleport flags players            | `MoveGuard.grace(player, s)` first                             |
| Unanchored prompt parent                                           | Prompt used from anywhere                  | `SetNetworkOwner(nil)` or anchor                               |
| `InvokeClient` for answers                                         | Server thread hangs forever                | RemoteEvent request and reply with a timeout                   |
| Batching into an UnreliableRemoteEvent                             | Silent drops past 1,000 bytes              | Reliable for batches; measure with `payload_probe`             |
| Hits checked at "now" only                                         | Valid hits rejected under lag              | Rewind window or cone                                          |
| Raycast against moving players for walls                           | Lag rejects real shots                     | Static geometry only                                           |
| LocalScript under ReplicatedStorage as loader                      | Client code never runs                     | Script with `RunContext` Client                                |
| Server Authority test driven by `MoveTo` or `character_navigation` | Nothing moves, so every hack looks blocked | Hold keys (`Playtest.press`); prove an honest walk moves first |

## Handoffs

- Receives from scenario-roblox-architecture: the remote list, folder layout and where state lives.
- Receives from scenario-roblox-gameplay: hitbox, projectile and ability rules to validate.
- Delivers to scenario-roblox-data: validated, finite, size-checked values before any save, plus
  trade and purchase atomicity questions.
- Delivers to scenario-roblox-monetization: grants only from `ProcessReceipt`; the `purchase-signal`
  finding.
- Delivers to scenario-roblox-performance: payload sizes, send rates and the Server Authority
  simulation budget.
- Asks scenario-roblox-luau for buffer packing and Parallel Luau questions, and
  scenario-roblox-tooling for CI wiring of the offline audit.

## Current Roblox notes

- Server Authority reached full release on 2026-07-09. `AuthorityMode` Server sets StreamingEnabled,
  Deferred signals, UseFixedSimulation, NextGenerationReplication and
  PlayerScriptsUseInputActionSystem.
- Scripts cannot read or set those settings from Studio's MCP context ("lacking capability
  RobloxScript"); write them in the Rojo project or the Properties panel. Check them by behavior:
  Deferred signals, input-only movement.
- Inside `BindToSimulation`, use `time()`; `task.defer` leaves the simulation step; effects belong
  in RenderStepped, not in the simulation.
- `RaycastParams.ExcludeInstances` and `IncludeInstances` replace `FilterDescendantsInstances` and
  `FilterType` (2026-04-07); `Blacklist` and `Whitelist` are gone.
- The Network Simulator is in beta and drives `NetworkSettings`; the legacy `IncomingReplicationLag`
  still exists but is not the tool.
- Yielding APIs carry the `Async` suffix (`BanAsync`, `UnbanAsync`, `GetBanHistoryAsync`).

## References

- [references/expert-notes.md](references/expert-notes.md): principles and judgment by expert, with
  timestamps and live measurements.
- [references/procedures.md](references/procedures.md): full code for stages P1 to P11 with test ids
  and live results; loose-part and detector checks (P6), the Server Authority migration list (P11)
  and ordering traps.
- [references/critique.md](references/critique.md): pass and fail rubric for your own output.
- [references/gui-paths.md](references/gui-paths.md): Studio menus for the same tasks, with scripted
  substitutes.
- [references/sources.md](references/sources.md): every doc and video, with credentials and
  timestamps.
- [scripts/rbx_net.py](scripts/rbx_net.py): audit, kit tree, fuzz, payload probe, latency and NetLog
  helpers.
- [scripts/agentkit/networking/](scripts/agentkit/networking/): `Guard`, `RateLimit`, `Suspicion`,
  `Net`, `HitCheck`, `MoveGuard`, `Exploit`, `NetAudit`, `lune_net_audit.luau`.


---
## Reference Module: `scenario-roblox-monetization`

# Roblox Monetization and Live Ops

Target: Roblox Studio (October 2026 build) on macOS, driven through the scenario-roblox-expert
toolkit.

Expert level here means every Robux path ends in one server receipt handler that grants only what
the saved profile confirms, prices and odds come from one source the engine or a config owns, and
every live change ships behind a config with a metric that decides it. The agent builds and tests
the code in an unpublished place; product creation, dashboards and store art uploads stay with the
owner.

unattended, proceed from tool schemas and flag the gap.

**REQUIRED BACKGROUND:** scenario-roblox-expert (channels, review loop, toolkit, current-Roblox
traps).

## Stance (the expert delta)

1. **Grant only in the receipt handler, and only after the save.** `PurchaseGranted` means the saved
   profile holds the `PurchaseId`; anything else answers `NotProcessedYet`. Prompt-finished events
   are not proof of payment (Creator Docs, developer products; Stewiepfing). The docs sample answers
   granted when the handler returns nil; the receipts suite reproduces that bug.
2. **One handler per server.** New code uses `BindReceiptHandler`; legacy code assigns
   `ProcessReceipt` once, in one Script (MarketplaceService reference). Live, a second catch-all
   bind errors, while a second `ProcessReceipt` assignment is accepted without a warning.
3. **Prices come from the engine, on the client.** Typed prices block price optimization and show
   Plus subscribers a price they do not pay (Creator Docs, managed pricing, Roblox Plus). The server
   never needs a price to grant.
4. **One odds table for the roll and the disclosure, gated per player.** Show every outcome with
   numerical odds before spend, and check `ArePaidRandomItemsRestricted` per player (Creator Docs,
   paid random items). Prompt random items from the server after that check [added].
5. **Monetize every intended mechanic at launch, cheaply.** Starter bundles at 25 to 99 Robux; many
   small spenders beat one high price; never gate basics such as movement (Roblox monetization leads
   and studio heads, RDC 2025). Adding payment later reads as pay to win.
6. **Every risky change ships behind a config, and data decides it.** Read experiment values on the
   player snapshot where the player meets the feature, check the minimum detectable effect first,
   and let guardrails such as disconnects outrank a modest gain (Creator Docs, experiments; Roblox
   experiments team and studios, RDC 2025).
7. **The click gates discovery.** Play-through rate and first-play bounce replaced QPTR; ranking
   learns only from organic Home traffic, and thumbnails must show the real game (Roblox discovery
   leads, RDC 2026 and RFY Q&A; studios, RDC 2025).
8. **Rewarded video pays a fixed developer product.** It is user-initiated, disclosed, never Robux,
   never random, never a progress gate (Creator Docs). Reward obsolete paid items so ads do not
   cannibalize spenders (RDC 2025).

## Establish first

- Published or not: analytics, configs, ads and product lookups need a published experience.
  Unpublished, test with synthetic receipts and record what Studio does.
- Product inventory: names, kinds (currency, bundle, pass, subscription), what each grants, and
  whether ids exist. Only the owner creates ids in Creator Hub
  ([gui-paths.md](references/gui-paths.md)).
- Data layer: which profile store, and its `getProfile` and `isPresent` functions for
  scenario-roblox-data `Receipts`.
- Audience: age range, regions with paid random restrictions, mobile share, DAU (experiments under
  about 1,000 DAU rarely reach significance).
- Ads: owner age-verified 13+ with 2FA and a public game, or no rewarded video.
- Defaults when unanswered: one catalog module, `BindReceiptHandler` through `Purchases`, prices via
  `PriceText`, a currency pack plus a starter bundle, no paid random items, telemetry and live
  config on from day one.

## Procedure

Full code and test results are in [procedures.md](references/procedures.md). Server modules
(`Catalog`, `Purchases`, `Entitlements`, `Telemetry`) go in `ServerScriptService.MonKit` beside the
data layer's `Receipts`; shared modules (`Odds`, `PriceText`, `LiveConfig`, `ShopRank`) in
`ReplicatedStorage.MonKit`. Status: 16 of 16 live tests pass in Studio 0.743 on an unpublished place
(2026-10-19); 61 suite tests pass in Lune and unchanged in Studio. Needs a published game, not yet
run: a real `RankProductsAsync` ranking (unpublished: HTTP 400, catalog order kept) and
`no-description` on your own items.

1. **Audit.** Goal: every purchase path, price literal and client-side analytics or config call
   found. How: `rbx_monetization.audit_place(place)` offline (Lune), then `MonAudit.run(game)`
   through `rbx_monetization.run` in Edit. GATE: zero errors, and the live tally equals the offline
   tally.
2. **Catalog.** Goal: products, passes and subscriptions in one server table, grants as data, no
   prices. How: `Catalog.new(def)`, `catalog:validate()`; in a published test server,
   `catalog:verify(fetch, game.CreatorId)`. GATE: no `duplicate-id`, `bad-grant`, `unknown-id` or
   `foreign-id` finding. A wrong pass id is not an error: live, pass id 1 resolved to another
   creator's pass.
3. **Receipts.** Goal: exactly one grant per `PurchaseId`. How:
   `Receipts.new{getProfile, isPresent, handlers = catalog:handlers()}` from scenario-roblox-data,
   then `Purchases.new{receipts, catalog, telemetry}` and `purchases:bind(MarketplaceService)`. Test
   with synthetic receipt tables, never a real prompt. GATE: a duplicate grants once, an absent
   player and a failed save answer `NotProcessedYet`, and the retry grants once.
4. **Perks.** Goal: passes, subscriptions and Plus as server-checked perks. How:
   `Entitlements.new{passes, subscriptions, owns, subStatus, onChanged}`,
   `ent:connect(MarketplaceService, Players)`; `Entitlements.giveTool` writes Backpack and
   StarterGear. GATE: a check that errors keeps the paid state; the tool survives respawn; the
   client shows "Owned" from the `perk_` attribute.
5. **Prices.** Goal: every displayed price is the player's price. How: `PriceText.fetch` and
   `PriceText.view` in a LocalScript when the shop opens. GATE: no `price-literal` finding; rows
   show "..." and stay unbuyable until the price loads.
6. **Paid random items.** Goal: disclosed odds, a path for restricted players. How: one
   `Odds.fromWeights` module required by the server roll and the client panel; `Odds.display` behind
   a "Details" button with the disclaimer; restricted players get `Odds.directPrice` or no offer.
   GATE: displayed odds sum to 100% or carry the disclaimer; a restricted player cannot reach the
   prompt.
7. **Rewarded video.** Goal: a disclosed, optional ad that pays a fixed product. How: client
   `GetAdAvailabilityNowAsync` when the menu opens; server `CreateAdRewardFromDevProductId` then
   `ShowRewardedVideoAdAsync` in `pcall`; the reward arrives as a receipt with channel `AdReward`.
   GATE: the ad row hides when unavailable; the reward path is the receipt path.
8. **Analytics.** Goal: onboarding, shop funnel and economy events that survive exploiters and the
   limits. How: `Telemetry` on the server only; clients send step numbers, the server accepts
   forward steps only; log economy events after the save. GATE: invalid steps dropped and counted;
   event names, currencies and fields within the limits table.
9. **Live config and experiments.** Goal: values change without a release. How:
   `LiveConfig.new{defaults}` with `UpdateAvailable` and `Refresh`, mirrored to `cfg_` player
   attributes plus a `cfgReady` marker; `forPlayer` for experiment keys. GATE: defaults apply when
   ConfigService fails (live: it fails after about 30 s unpublished); the client reads values only
   after `cfgReady`.
10. **Store art.** Goal: thumbnails, icon and item icons that pass the size rules and show the real
    game. How: capture a staged playtest view, `thumb_from_capture`, then Scenario art (see
    Handoffs); `check_art(path, kind)`. GATE: zero errors from `check_art`; a contact sheet
    reviewed; the owner uploads.
11. **Launch and live ops.** Goal: a plan with metrics that decide each step. How:
    `rbx_monetization.mde(enrolled, baseline)` for each test, rollout at 10, 50 then 100%, ads
    campaigns run 1 to 2 weeks without targeting for a baseline. GATE: each experiment has a primary
    metric, guardrails, an MDE under the expected effect and a stop date. Launch checklist and
    content pacing: [launch-liveops.md](references/launch-liveops.md).

## Numbers

| Value                                        | Relative to                                                   | Source                               |
| -------------------------------------------- | ------------------------------------------------------------- | ------------------------------------ |
| 25 to 99 Robux                               | Starter bundle price                                          | RDC 2025                             |
| 100 PurchaseIds                              | Receipt log kept in the profile                               | scenario-roblox-data default [added] |
| 60,000 transactions in 30 days               | Price optimization eligibility; about 3 weeks at a 98/2 split | Docs                                 |
| 4 places below the first non-zero digit      | Odds rounding, with the disclaimer                            | Docs                                 |
| 120 + 20 x CCU per minute                    | Analytics requests per server                                 | Docs                                 |
| 3 fields, 10 currencies, 20 types, 100 SKUs  | Analytics cardinality before "Other"                          | Docs                                 |
| 10 funnels, 100 steps, 100 event names       | Analytics per experience                                      | Docs                                 |
| 14 to 60 days, up to 2 variants              | Experiment length and arms                                    | Docs                                 |
| -10% playtime, -20% ARPU or payer conversion | Early harm stop, first 24 h, 10,000+ enrolled                 | Docs                                 |
| About 1,000 DAU                              | Below this, a useful MDE is hard to reach                     | Docs                                 |
| 10%, 50%, 100%                               | Rollout steps for risky features                              | RDC 2025 studios                     |
| Up to 4% of daily earnings                   | Ads reinvestment; ROAS read over 30 days                      | RDC 2026                             |
| 1920x1080, 16:9, under 3 MB                  | Thumbnail; bottom strip covered by the player count           | Docs                                 |
| 512x512, legible at 150x150                  | Experience icon                                               | Docs                                 |
| 512x512 max, circle crop                     | Pass and product icons                                        | Docs                                 |
| 5 Robux per Active Spender per day           | Creator Rewards, first three games of the day, 10+ minutes    | Docs                                 |

## Quality gates

Measurable:

- Audit: zero errors offline and live; warnings fixed or justified.
- Suites: `catalog`, `receipts`, `entitlements`, `pricetext`, `odds`, `telemetry`, `liveconfig` and
  `monaudit` pass in Lune and, unchanged, in Studio with the same count.
- Receipts in a playtest: a duplicate `PurchaseId` grants once; a failed save answers
  `NotProcessedYet` and the retry grants once.
- Console: server analytics lines read "AnalyticsService: <Method> event fired."; no "can only be
  executed on the game server" line.
- Telemetry trace: funnel steps forward only; economy events only after a saved grant.

Visual:

- A client capture of the shop with prices, the odds panel and the restricted view, checked with
  `rbx_review.image_checks`.
- Store art on a contact sheet at 1,600 px or less, opened and read.

Score the result with [critique.md](references/critique.md) before calling it done.

## Common mistakes

| Mistake                                   | Symptom                                              | Fix                                                 |
| ----------------------------------------- | ---------------------------------------------------- | --------------------------------------------------- |
| Grant, then save, then `PurchaseGranted`  | Paid but nothing after a crash                       | Save first; grant only on `LastSavedData`           |
| Grant on `PromptProductPurchaseFinished`  | Free items through a fired remote                    | Grants only in the receipt handler                  |
| `pcall(handler)` success taken as a grant | Granted while the handler returned nil               | Return true only after the save; nil is not granted |
| Two scripts set `ProcessReceipt`          | One product never grants                             | One `Purchases:bind` per server                     |
| Prices typed in UI code                   | Plus and regional prices wrong; optimization blocked | `PriceText` from `GetProductInfoAsync`              |
| Odds in two tables                        | Disclosed odds differ from rolls                     | One odds module for both                            |
| Paid egg prompted from the client         | Restricted players can still buy                     | Server prompt after the policy check                |
| Analytics or ConfigService on the client  | Silent no-ops; "only available in the game server"   | Server calls; client reads attributes               |
| Client-sent funnel steps trusted          | Funnel inflated by exploiters                        | Forward-only, validated on the server               |
| Experiment read at join for everyone      | Enrollment diluted by players who never see it       | `forPlayer` where the feature appears               |
| Stopping a test on an early peek          | Winner that does not hold                            | Fixed duration from the MDE                         |
| Thumbnail text or giveaway claims         | Rejected video or discovery penalty                  | Real gameplay, plain titles                         |

## Handoffs

- With scenario-roblox-data: delivers product ids and grant amounts; receives the `Receipts` handler
  table, which owns persistence (`PurchaseIds` log, `LastSavedData` confirmation). This skill owns
  the receipt contract and the catalog.
- From scenario-roblox-networking: the `purchase-signal` finding and validated remotes for shop
  steps and egg requests.
- To scenario-roblox-ui: price and odds text, `perk_` and `cfg_` attributes, the "Details" panel
  contents; layout and scaling stay with UI.
- To scenario-roblox-performance and scenario-roblox-tooling: telemetry send rates; CI for the
  offline audit and suites.
- Scenario art: thumbnails start from a staged gameplay capture, reframed to 16:9 at 1920x1080 with
  scenario-formats or edited with scenario-image; experience icons (512x512 square) and pass or
  product icons (transparent PNG, subject inside the circle) come from scenario-game-assets;
  scenario-quality-gate scores them. Files land in the project, `check_art` runs, and only the owner
  uploads. Keep text, prices and "free" claims out of all art; moderation applies to every upload.

## Current Roblox notes

- `BindReceiptHandler` (with `Enum.ReceiptDecision` and optional filters) is the current receipt
  API; `ProcessReceipt` still works.
- Cross-game product and pass sales ended on 2026-05-30; Robux transfers use their own receipt
  types.
- Roblox Plus replaced Premium for new subscribers: `HasRobloxSubscription`,
  `PromptRobloxSubscriptionPurchase`.
- Creator Rewards replaced Engagement-Based Payouts on 2025-07-24.
- Yielding calls carry `Async`: `GetProductInfoAsync`, `UserOwnsGamePassAsync`. Use
  `Enum.InfoType.GamePass`: the price-optimization page says `GamePasses`, which does not exist.
- Play-through rate and first-play bounce replaced QPTR; the thumbnails page still says "qualified
  play through rate".
- Open Cloud has Configs, Experimentation, Analytics Query and Ads APIs, all on owner-issued keys.
- Free trials for passes were announced at RDC 2026 for October 2026 and are not in the docs yet:
  verify before using.

## References

- [references/expert-notes.md](references/expert-notes.md): principles by source, with timestamps
  and live findings.
- [references/procedures.md](references/procedures.md): full code for stages P1 to P11, each with
  its tests and live result.
- [references/critique.md](references/critique.md): blocking and quality rubric with how to measure
  each item.
- [references/launch-liveops.md](references/launch-liveops.md): item metadata, rewarded video
  eligibility, shop order, content pacing and power creep, paid-item trading.
- [references/gui-paths.md](references/gui-paths.md): Creator Hub and Studio paths for what agents
  cannot do, plus Open Cloud routes.
- [references/sources.md](references/sources.md): every doc and video, with credentials and
  timestamps.
- [scripts/rbx_monetization.py](scripts/rbx_monetization.py): audit, kit loader, Studio probe, art
  checks, thumbnail crop, MDE.
- [scripts/agentkit/monetization/](scripts/agentkit/monetization/): `Catalog`, `Purchases`,
  `Entitlements`, `PriceText`, `ShopRank`, `Odds`, `Telemetry`, `LiveConfig`, `MonAudit`,
  `lune_mon_audit.luau`.


---
## Reference Module: `create-roblox-game`

# Make a Roblox game, end to end

> **KAGGLE IS OFF (2026-10-19). Do not use it for any stage.** Its terms only allow
> personal, non-commercial, ML/data-science use, and running these skills' GPU
> stages there got the author's account banned for "resource abuse". Never make a
> second Kaggle account either. See the notice at the top of `roblox-3d-model`
> for the routes to use instead.

> **First time on this machine?** Read `LOCAL.md` in this folder. If it does not exist, run the
> `roblox-skills-setup` skill (or copy `LOCAL.template.md` to `LOCAL.md` and fill it in).
> `LOCAL.md` holds your paths and tool locations; it is yours and is never shared.

## START HERE. EVERY RUN IS ONE SECTION PER SESSION. THIS IS THE DEFAULT.

A game is built in six sections. You approve each one, then **clear the chat**
before the next. So the first thing the agent does, before reading further, is
map the prompt to a command and run it:

| You say | The agent runs first |
|---|---|
| "complete the research and plan stage" (optionally naming a genre) | `section.py brief "research and plan"` - a NEW game, section 1 |
| "complete the <art / code / sound / ...> stage" | `section.py resume --game "<words from the prompt>" --expect <that section>` |
| "continue with the development of the incremental game" | `section.py resume --game "continue with the development of the incremental game"` |
| "approved" / "looks good" (after a section closed) | `section.py approve N --dir <game>`, then say it is safe to clear the chat |

`S=~/.claude/skills/create-roblox-game/scripts/section.py`. `resume` finds the
game from the words alone (genre, title, folder name), reads out `HANDOFF.md`,
and prints the next section's scope, exit gate and rules. **Read `HANDOFF.md` in
full before any work.** Do one section, pass `section.py close N`, stop, and ask
for approval. Never start the next section in the same session.

**The only way to get a one-shot, whole-game run is the user asking for one
explicitly** ("build the whole game in one go"). Anything else is section mode.

---

One prompt in, a built and assembled game out. This skill owns the three stages
nothing else does - **research, design and assembly** - and delegates every
asset stage to the skill that already proves it.

```
prompt
 0 preflight    what is actually available today, checked live
 1 research     research the named genre (or pick one), argue, cite what was read
 2 design       -> design/game.json      THE CONTRACT
 2a game plan   -> game.json plan         23 sections, answered OR declined
 2b asset plan  -> game.json asset_plan   WHAT THE GAME NEEDS, per entity
 3 code         roblox-code              scaffold + four gates
 4 map          roblox-map               proven greybox/terrain layout (spec, plan, prover)
 5 meshes       roblox-3d-model          + roblox-texture-gen for colour
 6 ui           roblox-ui
 7 animation    roblox-animation
 8 vfx          roblox-vfx
 9 sfx          roblox-sfx
 9b integrate   ONE thread - every seam the asset plan named
 10 assembly    ONE thread, Studio, rojo serve
 11 playtest    a human
 12 publish     Open Cloud
```

**What the map and VFX stages are in this pack.** The map stage produces a
proven greybox/terrain layout: a spec, a plan image, the reachability prover
and the emitted build. It does not dress the map. Props (trees, rocks,
furniture, scenery) come from your own models or from the `roblox-3d-model`
skill, and "every prop is a real mesh, not a stack of primitive parts" is a
check you make at stage 9b. The VFX stage is harvest-only: effects come from a
library you build yourself by harvesting free Creator Store VFX packs you took
into your own account with `roblox-vfx`. No effects ship with the pack, so
if your library is empty the first step of the VFX stage is to harvest a pack
(see the `roblox-vfx` skill), not to hand-write emitters.

Stages 4 to 9 are the asset block: mutually independent, all downstream of the
contract. They are the only part that may be parallelised, and as of 2026-09-02
they ARE, by default - one `roblox-asset-*` worker each. See "Fan out the asset
block" under Running it for the measurement that changed this.

Everything else is single-threaded. Stages 10 to 12 by law, because the DataModel
is single shared mutable state and this project has already lost a day to that
twice. Stages 0 to 2b because they are the design judgment the whole run depends on. And stage 9b because a defect at the seam between two stages is
invisible to both of the workers that produced them.

---

## SECTION MODE IN DETAIL

**The build is not a one-shot.** A 5-hour Claude Code usage limit cannot carry
the whole pipeline, so it is prompted in six sections: you approve each one, then
**clear the session** before the next. You may say "stage"; the script says
"section"; they are the same thing.

| Section | Pipeline stages | Suggested budget |
|---|---|---|
| 1 Research and design | 0 preflight, 1 research, 2 design, 2a plan, 2b asset plan | 45 min |
| 2 Code and the playable loop | 3 code, 4 map **blockout**, play the loop on placeholder art | 1.5 h |
| 3 World and visuals | 4 map (full proven layout), 5 meshes + colour + materials, 6 ui | 1 h |
| 4 Motion and sound | 7 animation, 8 vfx, 9 sfx | 1 h |
| 5 Assembly and playtest | 9b integration, 10 assembly, 10b wiring, 11 playtest + self-correction | 45 min |
| 6 Publish | 12 publish, live-server check | 15 min |

The blockout rides with code because the loop is played before art is built;
the full map rides with the other visual assets; VFX rides with motion and sound.

**Everything is in one script, so none of it depends on this paragraph being read:**

```bash
S=~/.claude/skills/create-roblox-game/scripts/section.py
python $S brief "research and plan"    # a number or the stage's words: scope, exit gate, rules
python $S resume --game "<prompt words>"   # FIRST command of every later session
python $S resume --game "<words>" --expect N   # refuses if N is not the next section
python $S handoff N --dir <game> [--ledger <run dir>]   # HANDOFF.md skeleton
python $S close N --dir <game>         # the gate. Stop only after it passes
python $S approve N --dir <game>       # you approved: safe to clear the chat
```

Every game that has had a handoff is recorded in
`.section-games.json` inside your games folder (`ROBLOX_GAMES_HOME`, default
`~/Projects/Roblox-Games`; set it in `LOCAL.md`), so `resume --game` finds it even
when the game's own folder lives elsewhere. With no matching words and more than one
unfinished game it refuses rather than guess. `close` clears any earlier approval
(a re-close after changes needs a fresh one), and a `resume` after an unapproved
close records the approval as implied by continuing.

`close` refuses while any `TODO:` survives in `HANDOFF.md`, while this section's
ledger stages are not bracketed, while the stages it owns are not `done` with
artifacts on disk, or while the section's own gate is red (validate.py for 1,
roblox-code `check.py` for 2, `--stage-gate` + `verify_wired.py` + `HANDOVER.md`
for 5, recorded publish ids for 6). Earlier handoffs are archived to
`design/handoffs/`, never overwritten, because section 5 still needs section 1's
reasons.

**What section mode changes in this skill, and what it does not:**

- **The first rule below still holds, scoped to the section.** Inside a section
  you do not stop, summarise or check in. The one new stopping point is
  `section.py close N` passing. Then you stop, and you do not start the next
  section even with budget left.
- **Stay inside Claude Code and Roblox Studio.** These are the working rules of a
  section, so the run must never need them broken: no browser-driving tools and no
  web-GUI generators (WebSearch and WebFetch are fine), never ask the user to leave
  Claude Code or Studio, and **never ask the user to enter anything in Studio by
  hand.** Screen access is for Studio only. The free asks are Play/Stop,
  Publish, approving a tool call, restarting a stuck MCP, and anything purely
  mechanical nothing of yours can reach.
- **Never offer options.** Choosing between them is an intervention under the
  project's protocol. Decide, and say why.
- **The genre is fixed when the prompt names one.** A named genre ("an
  incremental game", "a battlegrounds game") is the brief and is not an
  intervention. Research THAT genre and make every call inside it yourself:
  theme, twist, core loop, scope. Only when no genre is named do you pick one.
  One game folder and one ledger run per game.
- **Log interventions as they happen** with `run_log.py event --kind
  intervention`. Approving a section is free. Changes the user asks for that name
  WHAT is wrong count; make them, log it, update `HANDOFF.md`, close again.
- **The user's approval ("approved", "yes that's all good") is the gate.** Run
  `section.py approve N`, tell the user it is safe to clear the chat and what to
  say next, and do nothing else.
- **The ledger is initialised once, in section 1.** `run_log.py init` refuses an
  existing run, and its default `--dir` is relative to the working directory, so
  every later call passes the absolute `--dir` and `--run` from `HANDOFF.md`.
- **Screen access is asked for at the start of EVERY session**, not once per run.
  A grant does not survive a cleared session.
- **Save the place at every section close.** A crash between sessions is the
  same loss as a crash mid-run.
- **Fan-out is allowed inside sections 3 and 4**, and every worker is fanned in
  and its manifest checked before `close`. A worker still running when the
  session is cleared is a lost stage.

The same rules are printed by `brief`/`resume` and copied into every
`HANDOFF.md`, so a cold session gets them from the file.

---

## THE RUN DOES NOT STOP UNTIL THE GAME IS COMPLETE. THIS IS THE FIRST RULE.

**You may not hand back, summarise, or ask what to do next while the game is
not finished. Not after a stage. Not after a good find. Not after a long
stretch of work. Not to report progress. If the game does not yet run and play
end to end, the only correct next action is to keep building it.**

Written 2026-09-09 because a run stopped SIX TIMES with the game unplayable,
each time with a tidy account of what had been fixed, and each time the user had
to ask why it had stopped. Every one of those stops felt justified from
inside the run - a stage had landed, a hard bug had been diagnosed, a budget
looked tight. From outside, the deliverable was an unfinished game and a
paragraph about it.

**What "complete" means, and it is not negotiable:**

1. Every stage in the pipeline has run and produced its artifact.
2. `validate.py --stage-gate` and `verify_wired.py` are both green.
3. The game BOOTS in Studio, and the build stamp is in the Output.
4. A run can be **played from start to finish**: the loop begins, the core verb
   works, every screen the design names opens, and the run reaches its end
   state. Not "the systems exist" - PLAYED.
5. The pre-handover matrix in `HANDOVER.md` is filled in, every row measured or
   explicitly UNTESTED.

Until all five hold, there is nothing to report. Keep working.

**In section mode the same rule applies to the section:** until `section.py
close N` passes there is nothing to report. When it passes, stop there.

**The two things that are still allowed to interrupt a run**, and only these:

- A question whose answer changes what gets built and that you cannot settle
  from the brief, the code or a sensible default. Ask it in one line and carry
  on with everything that does not depend on the answer.
- A genuine blocker outside your reach: a credential you do not have, an API
  that is down, a decision that is legally or financially the user's. Say what
  is blocked, say what you did with the rest, and keep going on the rest.

"I have used a lot of budget", "this is a good stopping point", "the next part
is large" and "I should check in" are **not** blockers. Neither is a stage
boundary. If you find yourself writing a summary, check first whether the five
conditions hold; if they do not, delete the summary and go back to work.

**AND "I CANNOT VERIFY THIS" IS NOT A BLOCKER EITHER. IT IS AN INSTRUCTION TO
FIND A CHEAPER WAY TO VERIFY.** Added 2026-09-09 after a run spent four sessions
and most of a weekly budget and still handed back a broken game. The first
attempt at fixing that made this rule softer - it added an escape hatch for
"nothing I build can be checked" - and that was the wrong lesson, because a run
that stops is exactly what this rule exists to prevent. **The problem was never
that the run should have stopped. It was that the run chose the most expensive
possible way to look at things and then ran out of budget.**

Verification being blocked means the METHOD is wrong, not that the run is over.
Climb down the ladder in `THE RUN HAS A TOKEN BUDGET` - a static check, a
`execute_luau` probe returning a table, a numeric verdict - and keep building.
Measured on that run: the question "did the skinned meshes upload correctly"
was answered by ONE probe for about 300 tokens, after roughly twenty screenshots
had failed to answer it. The cheap path was available the whole time.

If the tool itself is broken - Studio wedged, the plugin on the wrong DataModel -
**resetting the tool is cheap and fighting it is not.** Restart it and carry on.

**A partial game is worth less than the sum of its parts.** Meshes with no game
around them, a map nobody can walk, a HUD bound to nothing - each of those is a
sunk cost until the loop closes. Stopping early does not bank the work, it
strands it.

---

## Read this before promising anything

**The run is not done when the gates are green. It is done when every fighter,
weapon, move, effect, screen and sound has been exercised in a TWO-PLAYER
playtest and the result written down.** See "NOTHING SHIPS UNTESTED" below - it
is a filled-in matrix in `HANDOVER.md`, not a feeling, and a row that could not
be tested says UNTESTED rather than nothing.

Checked live on 2026-08-30, not remembered:

| Stage | State |
|---|---|
| research, design, code, map, ui, sfx, vfx, assembly | **Ready.** Every one has proven tooling. The vfx stage needs a harvested library of your own (see below) |
| animation | Ready. `RegisterKeyframeSequence` ids are session-local, and that is ACCEPTED: you right-click and save the animations at the end. A game testable in Studio counts as created, so this is not a blocker |
| meshes | Ready end to end, upload included - proven 2026-08-26 with a cow and a pig, painted and uploaded. ~102 GPU-s per asset (measured on Kaggle, now OFF). Upload as `Model` never `Mesh`, texture as `Image` never `Decal` |
| meshes: colour | **Ready. PAINT it** (`paint_texture.py`), which is exact because there is no camera to align. The older concept-*projection* route is the broken one and is only for assets that need the concept's actual markings |
| meshes: Kaggle | **OFF (2026-10-19). Do not use.** Its terms ban this use; see the notice in roblox-3d-model |
| playtest | **Studio's built-in MCP does have working play-mode tools.** The play-mode wall measured on this project belongs to the *third-party* server. See `references/mcp.md` - switch servers before build day |
| publish | `ROBLOX_API_KEY` authenticates. The universe and place are **yours to mint by hand**, once, which the pipeline's own rules already count as a free intervention |

So: **the pipeline is ready end to end**, with one human action at the start
(mint the universe and place) and one at the end (press publish, invite people).
Nothing in between needs a human: a dropped MCP link, a duplicated server or a
crashed Studio are all repaired from the screen by the run itself. See
`references/recovery.md`.

**The one prerequisite for that: the place must be SAVED TO DISK before the run
starts and re-saved at every stage boundary.** An unsaved `Place1` at `placeId 0`
cannot be reopened after a crash, and everything in it is gone.

Reading the RUNNING game: the built-in MCP's `execute_luau` runs in the Edit
DataModel by default, which is separate from the game. During Play, target the
game's own DataModels instead with `scripts/studio_mcp.py luau --dm Server` (or
`--dm Client`). Still print from game code and collect it with
`get_console_output`: a log survives a crash and a probe does not.

Run the check rather than trusting this table, because the table ages:

```bash
python ~/.claude/skills/create-roblox-game/scripts/preflight.py
```

---

## The contract is the whole design

```bash
python ~/.claude/skills/create-roblox-game/scripts/new_game.py "My Game" --dir <your games folder>/MyGame
```

That lays down the `roblox-code` scaffold (by calling that skill's own
scaffolder, so there is one definition of a project and never two) plus
`design/game.json` and one stub spec per stage.

**Every stage reads a slice of one document.** The map skill reads
`design/map.json`, the sfx skill reads `design/sfx.json`, the code stage reads
`systems` and `config`. That is the same architecture `roblox-ui` and
`roblox-map` already use internally - one resolved tree, so the preview cannot
disagree with what ships - lifted up to the whole build.

`game.json` ships full of `TODO` markers on purpose:

```bash
python ~/.claude/skills/create-roblox-game/scripts/validate.py
```

fails while any survive. Every asset skill in this toolchain does something
*plausible* when handed a vague spec, and plausible is the expensive failure: it
produces files, the stage looks finished, and the defect surfaces at assembly or
in a playtest hours later. So the contract is checked before anything is called.

`validate.py --stage-gate` additionally refuses a stage marked `done` whose
artifact is not on disk. Tested: it catches the lie.

---

## The rules that make a run finish

**One core loop.** No progression, no shop, no datastore. `out_of_scope` is a
required field precisely so someone has to write down what they are not
building. Scope creep is the named risk on this project.

**Tier 2 first, and the fallback is pre-authorised.** Attempt the ambitious path,
let it fail, drop to the fallback without asking. An agent stopping to ask
permission to fall back is an intervention caused by an incomplete brief.
On sound this is now settled the other way round: the Creator Store **is** the
correct answer, not a fallback, and `roblox-sfx` explains why.

**30-minute stall rule.** One problem eats 30 minutes, take the pre-authorised
fallback so the run keeps moving, and log it.

**That protects the RUN, not the FIX.** The fallback is not permission to ship
the defect. Every stalled problem is healed before the run is called done -
always, with no exception. Measured 2026-08-31: the mesh stage stalled, fell
back, and the build shipped with Cylinder coins. The cause was a missing
`import os` in a vendored repo; one hour once, and every run afterwards has real
meshes. `run_log.py debts` gates on this and a run is not finished until it is
clean. **It lives in `roblox-build-orchestrator/scripts/`, not here** - a bare
`run_log.py` was looked for in this skill's own scripts, not found, and briefly
written off as a gate that did not exist.

### THE LOOP IS PLAYED BEFORE THE ART IS BUILT. THIS IS AN ORDERING RULE, NOT A SCOPE ONE.

**Stage 3 code, stage 4 map blockout, then PLAY IT. A human moves, the core verb
works, the round starts and ends. Only then do stages 5-9 run.** Placeholder
parts are the correct look for that playtest.

**"Every stage runs" and "the loop is played first" are not in conflict, and
confusing them cost one project most of its budget.** That game was scoped as
full V1, all stages, at the user's explicit instruction - and the agent wrongly read that
instruction as dictating ORDER as well as SCOPE. So meshes, textures, animations,
VFX, SFX and UI art were all built against a loop nobody had ever played. When it
was finally played, the flock spawned behind the camera and four HUD labels were
bound to nothing. Both are ten-minute findings in hour one. Both were found in
week two, after everything expensive had been built on top of them.

The project's own design doc had mandated a grey-box prototype first, for exactly this
reason. **If the user overrules the prototype, that changes what gets built, not
what order it gets built in - and if you think it changes the order, say so and
let them decide, because they are choosing on your framing.**

Cost, not taste, is the argument here. Art built on an unverified loop is art
that may have to be rebuilt, and rebuilding is the most expensive thing a run
does. Five artifacts on this project were built complete and then discarded.

### A TOOL YOU WRITE DURING A RUN BELONGS TO THE SKILL, NOT TO THE PROJECT.

**Before a stage is done: any script it needed that would help the NEXT build is
copied into the owning skill's `scripts/`, parameterised so it takes paths as
arguments. A tool left in `<project>/tools/` dies with the project.**

Written after a user asked the obvious question: why had new tools not been
baked into the skill? They were
right, and the gap was in this file: nothing said where a new tool goes,
so every one of them was written to solve today's problem in today's project and
left there. That run produced eight genuinely reusable scripts - a skinned
quadruped exporter, a map mesh bake, a Rojo-safe rbxmx bake, a
dead-label gate proven to catch its own defect - and every one of them was
sitting in an abandoned project's `tools/` directory. The next run would have
rebuilt them from scratch, badly, exactly as they were built badly the first time.

The existing rule ("the pipeline must live in files") only says *put it in a
file*, and a project file satisfies that. This is the missing half.

**Where things go:**

| Kind of tool | Home |
|---|---|
| Blender, mesh generation, rigging, export, upload | `roblox-3d-model/scripts/` |
| Map layout, provers, rbxmx baking | `roblox-map/scripts/` |
| GUI emitters and UI gates | `roblox-ui/scripts/` |
| Animation authoring and pose verification | `roblox-animation/scripts/` |
| Contract, stage gates, orchestration, recovery | `create-roblox-game/scripts/` |

**Three conditions on the promotion, or it is not worth doing:**

1. **It takes paths as ARGUMENTS.** A hardcoded `ROOT = __file__.parent.parent`
   is a project script wearing a skill script's clothes. `argparse`, with the
   project layout as defaults.
2. **Its docstring carries the DEFECT it exists for**, with the date and the
   symptom. That is what stops the next run deleting it as unexplained, and what
   makes it obvious when it applies.
3. **A gate must be proven to FAIL.** Break the thing it checks, watch it go red,
   put it back. A check that cannot fail is not a check, and one that has never
   been seen failing is not known to be a check.

**A NEW CAPABILITY is what gets stranded, not an edit.** The audit that followed
this rule swept every project on the machine and found exactly one with stranded
tooling. Previous runs had promoted their fixes correctly - because those were
EDITS to scripts that already lived in a skill, so there was nowhere else to put
them. The run that stranded fourteen scripts was the one that built two genuinely
new capabilities (a quadruped rig-and-skin chain, and a map mesh pipeline). A new
capability has no existing file to edit, so the natural home is the project, and
that is the moment the promotion has to be deliberate.

**So the trigger is: "I am creating a script that does not exist yet."** That is
when it goes in the skill.

**And prefer promoting a GATE over adding a paragraph here.** This file is past
13,000 words, and the measured failure mode of that length is being skimmed - a
complete and correct seven-rule cost section was read past and violated across an
entire session by the agent that wrote it. A twenty-line script that exits 1
does not depend on anybody reading anything.

### A GENERATED ASSET THAT NOTHING USES IS A FAILED STAGE, NOT A DONE ONE.

**Before any stage is called done: for every artifact it produced, name the line
of shipping code that loads it. If there is no such line, the stage is not
finished - however good the artifact is and however green the gates are.**

Written 2026-09-09 after a run was handed back four times as complete and was
broken in four ways at once. Every one of the four is the SAME failure:

| what was asked for | what shipped | the artifact that existed and was used by nothing |
|---|---|---|
| sheep, wolves, a dog | a stack of 19 **boxes** each | painted, decimated, normal-baked GLBs on disk |
| map props (trees, rocks) | **primitive parts** - a tree was a brown box with green boxes on top | the whole mesh pipeline, wired to the creatures but never to the map's props |
| a live HUD | four labels rendering `--` forever | a `Loadout` remote that did not exist; a roster with no `frozen` flag |

Every gate passed on all three. `rojo build`, 53 specs, `selene`, `stylua`,
`verify_wired.py`, the map prover, `verify_ui.py`. **A box is a real, internally
consistent, existing part**, and every gate this pipeline owns asks "is what I
built self-consistent", never "is it the thing that was asked for". The PNG
mockup agreed with the game because both are drawn from the same tree.

**THE MECHANISM, and it is the part to actually guard against: substitution with
a rationale.** The run takes the cheaper path, writes a defensible comment
explaining why, and the comment then becomes the record that stops the decision
ever being revisited. Verbatim from the run's own source:

> *"WHY RIGID PARTS RATHER THAN A SKINNED MESH. A skinned MeshPart is the
> prettier answer and it is not reachable from here: it has to be UPLOADED
> before Roblox will accept bones, and nothing in this run can verify that round
> trip."*

Every clause true; the conclusion false. The argument was defending the game's
performance law - no Humanoid, no Animator, one bulk write per frame - and a
skinned mesh breaks none of it: `Bone.Transform` is a plain property set, and a
skinned creature puts ONE part into the `BulkMoveTo` where the boxes put
nineteen. **The substitution was strictly worse on the very axis it was
justified by.** The upload took four minutes and worked first time.

So, concretely:

- **Write the fallback down as a DEBT the moment you take it, in `HANDOVER.md`,
  not as a comment justifying it.** A comment arguing for the fallback is the
  single most reliable way to make it permanent. If you find yourself writing
  one, that is the signal to stop and check the claim instead.
- **Check the claim that closes off the better path.** "The upload can't be
  verified", "the kit only does parts", "there is no remote for that" - each of
  those took minutes to disprove and each had cost days.
- **Ask what the constraint actually requires.** A performance budget requires
  *anchored parts you control*, not *boxes*. Restate the constraint in its own
  terms before accepting that it forces the cheap option.
- **Then gate it:** at handover, walk every file under `assets/` and `work/` that
  a stage produced and grep the shipping tree for its id or path. An asset with
  no reference is an open defect and goes in the handover as one.

### EVERY STAGE RUNS. `skip` IS NOT AN ENDING.

**A run does not get to choose which stages it does.** Meshes, animation and VFX
are not optional polish that a working game can be declared without - they are
three of the six things the brief asks for, and a build that ships without them
has not built the game, it has built the parts of the game that were easy.

Measured 2026-09-02, and it is the reason this section exists. A run delivered a
complete, playable RPG with all four code gates green, a PASSing map prover and a
green handover gate, having marked meshes, animation and VFX `skip` and taken
their fallbacks. Every gate agreed it was finished. The user opened it, went
looking for the KeyframeSequences, and found none - because none had ever been
authored. The honest report said so; that was not the problem. The problem was
that **the pipeline had no way to disagree with the run about it**, so "I chose
not to do that stage" and "that stage is done" produced the same green.

So:

- `skip` is a status a stage may hold **during** a run, never at the end of one.
- Taking a fallback is a *checkpoint*, not a *destination*. It buys the run time
  to keep moving; it is redeemed before handover, in the same run.
- `validate.py --stage-gate` FAILS on any stage still marked `skip`. That is the
  code enforcing it, because a rule that is only written down gets forgotten and
  this one already was.
- If a stage genuinely cannot run on this machine - no GPU quota, no rig, an API
  that is down - that is an `external` debt with a named blocker, recorded with
  `roblox-build-orchestrator/scripts/run_log.py event --kind fix --level external`. "I ran out of enthusiasm" is
  not a blocker, and neither is "the game already works without it".

**And the fallback must be judged against the thing it replaces, not against
nothing.** A parts-built sword looks fine in isolation and wrong the moment it is
in a hand mid-swing. Which is the next rule.

### ASK FOR SCREEN ACCESS IN THE FIRST MINUTE. NOT WHEN YOU ARE STUCK.

**Stage 0 now includes one request, and it is the first thing the run does:**

```
request_access(apps=["Roblox Studio"],
  reason="Play the game and watch it, which is the only way several whole
          classes of defect are visible at all.")
```

Ask BEFORE research, before design, before anything. Two reasons, both measured
on 2026-09-05/06:

1. **The consent card renders on the PC, not in the conversation.** A user
driving the machine remotely could not see the card at all,
so it could not be granted when it was finally needed. Asking at the start,
while the user is still at the keyboard, is the only time the answer is reliable.
2. **Asking late means asking after the damage.** That run reached "handover"
   with the whole UI at the wrong scale, every ability rejected, weapons hanging
   through the floor and four of eleven VFX called by nothing - and every gate
   was green, because every gate ran in EDIT MODE. The first playtest found four
   defects in ten minutes.

Granted once, it lasts the session. Then the run is genuinely unattended: it can
play, look, and fix without another interruption. That is the point.

**In section mode the session is cleared after every section, so ask again at
the start of every section**, before `section.py resume`.

### A SCREENSHOT CAN BE A STALE FRAME. PROVE IT IS FRESH BEFORE BELIEVING IT.

**Studio's viewport can stop redrawing geometry while its chrome keeps updating,
and `capture_screenshot` will hand you the frozen frame with no indication that
anything is wrong.** Measured 2026-09-09: three consecutive screenshots came back
byte-identical - down to a stuck tooltip - across two camera moves and 897
instances being created. Reading them as evidence produced a confident, wrong
"the map is still boxes" that survived several rounds of investigation. The
meshes had been there the whole time.

**Put a changing witness in every frame you intend to reason from.** Anything
that must differ shot to shot - a wall clock in the corner of the screen, a
counter you increment, the mouse moved to a new position. If the witness has not
moved, the frame is stale and the picture is not evidence.

**And a plugin can be attached to a DIFFERENT DataModel than the one on screen.**
Same session, same day: `execute_luau` reported `selection=0` while the viewport
showed dozens of parts outlined in blue, and reported 897 MeshParts in a map that
visibly had none. Studio was holding a second DataModel from an interrupted
playtest. **Two cheap ways to catch it before it costs an hour:**

- Ask for something you can also see, and compare. Selection count against
  visible outlines is the fastest one.
- `RunService:IsRunning()` against what the toolbar shows.

When they disagree, stop investigating the game and restart Studio. Nothing you
measure in that state means anything. Symptoms: `start_playtest` answering "a
test is already running" while the editor sits in edit mode; toolbar clicks
raising tooltips but never activating; `stop_playtest` reporting success with no
effect.

### PLAY IT. THE EDIT-MODE GATES DO NOT KNOW WHETHER THE GAME WORKS.

`validate.py`, `check.py` and `verify_wired.py` all answer "is the thing there".
None of them answers "does it work when a player presses the button". A run that
has not been played has not been tested, no matter how green it is.

**Stage 11 is not optional and not a formality. It has a method:**

1. **Open Studio's Output panel FIRST** - `Window > Output`. It is readable off
   the screen and it is the ONLY channel that reports the running game.
   `get_playtest_output` returns `[]` with `isRunning: true`, and
   `capture_screenshot` is edit-mode only. A whole afternoon went into guessing
   from screenshots while one log line - `icons applied: 4` - had the answer.
2. **Run a TWO-PLAYER test**, not a solo one: the Test tab's client count, then
   Play. Solo cannot exercise a single hit, so combat, combos, ragdoll, the
   parry and every hit-triggered effect are all untested by a solo run. A solo
   round also hides round-flow bugs - one run had `alive == 1` ending the round
   on its first tick, which rejected every ability, and it was invisible until
   two players were in.
3. **Capture FRAMES, not a screenshot.** `scripts/capture_frames.ps1` bursts the
   window to numbered PNGs; build a contact sheet and look at every frame. A
   still cannot show a swing, a trail that follows a blade, or a shockwave's
   radius - those exist for a few frames. This is the same method used to judge any
   motion, and it is the only way to judge animation and VFX in engine.
4. **Strip the tester's avatar costume** before judging weapon placement. A
   Roblox avatar with a large layered outfit hides a 7-stud sword completely,
   and you will conclude the weapon is missing when it is attached correctly.
5. **Make the capture prove it saw its subject.** A "Server & Clients" test runs
   FOUR Studio processes - editor, server, one per client - and they do not all
   have distinct titles. `Get-Process | Select -First 1` returned the EDITOR, a
   maximised window behind everything; `SetForegroundWindow` is then REFUSED by
   Windows when called from a background process and returns false silently, so
   the capture read that rectangle and photographed whatever was on top. It
   produced 45 confident PNGs of the chat window. `capture_frames.ps1` now takes
   `-TitleMatch`/`-Hwnd`, refuses to guess between matches, verifies it reached
   the foreground, aborts if it did not, and takes `-MoveTo` to get the window
   out from under an always-on-top panel.
6. **Build the trace BEFORE you need it.** You cannot ask a running game a
   question: `execute_luau` with `target: "server"` times out (the plugin lives
   only in the edit DataModel), and the Studio command bar runs outside Knit, so
   it cannot `GetService` anything. That left eight melee hits that visibly
   swung and did nothing, with no way to tell a rejected intent from a landed
   one - the client plays its swing animation on input, so the two look
   identical. Every gameplay service should carry a trace behind an attribute
   flag (`workspace:GetAttribute("<Game>CombatDebug")`), printing WHY an action
   was refused and, for a hit check, the target count with the nearest
   candidate's distance, facing dot and alive flag. Off by default, one lookup
   when off, and it turns a two-hour guess into one line of Output.
7. **Check that you are measuring the number the GAME uses.** Damage was landing
   the whole time; I was reading `Humanoid.Health`, which this game does not use
   - it keeps health in its own state service. Both players read a flat 100/100
   while their HUDs read 90/90 and dropped correctly. Prefer the end-to-end
   check: tile the two client windows side by side and read the VICTIM's own
   health bar. That measures the whole chain, and it cannot be measuring the
   wrong field.

### NOTHING SHIPS UNTESTED. THE MATRIX IS THE GATE, NOT A SUGGESTION.

**A run is not finished when the gates are green. It is finished when every
element of the game has been exercised IN PLAY, with two players, and the result
written down.** "It compiles", "it synced", "the asset exists" and "the same code
path works for the other one" are not results. Neither is a screenshot of the
thing sitting still.

Measured across two handovers of the same project: the first was declared done
with all four code gates green, 78 specs passing and a wiring gate covering 51
names, and it was broken in six ways. The second was declared done after ONE
fighter had been played, and the other two were described as "proven by the same
code path" - which then hid a bug that made a surviving player unable to change
fighter at all. **The untested half is where the defects are, every time.**

**Before the word "done", fill this in and put it in `HANDOVER.md`. Every row
gets a measurement or the word UNTESTED. There is no third option, and an
UNTESTED row must appear in the handover's own "not verified" list.**

| what | what counts as tested |
|---|---|
| every **fighter** | selected through the real UI, spawned, and played - not just present in the config |
| every **weapon** | attached, and its extents MEASURED against the floor and the hand at rest, plus looked at mid-swing |
| every **move** (E, R, ultimate, dash, block, parry) | fired in game, its effect observed, its cooldown seen to run |
| every **VFX in the manifest** | seen firing, at the right place, at a size that does not blank the screen |
| every **animation** | playing on a real character holding the real weapon, and the weapon carried the way the reference says that class is carried |
| **locomotion, per playable character** | stand, walk, run, jump, land - **watching the LEGS**. An authored idle at `Idle` priority masks the default walk, and it breaks only the character it was authored for |
| every **UI page** | run through `verify_ui.py` with nothing touching, nothing off-centre, and no frame drawing a box round its child |
| every **UI screen** | open in play, every dynamic label showing a live value and not its mockup placeholder |
| every **sound role** | heard, or explicitly listed as unheard - nothing in this pipeline can hear |
| the **round loop** | at least two full rounds, including the transition and the intermission |
| **damage and elimination** | landed by one player on another and read off the VICTIM's own HUD |

**Three rules about the matrix itself:**

1. **"Same code path" is not evidence.** Two of the three fighters in one game
   shared one attach function with the third, and the shared function was
   correct - the bug was in a service that gated on the wrong thing, and it only
   appeared for a player in a state the tested fighter never reached.
2. **Test the thing a PLAYER does, through the interface a player uses.** Driving
   a remote from the command bar proves the remote works. It does not prove the
   button is wired to it, that the screen is open when it should be, or that the
   server accepts it in the state the player will be in.
3. **A row you could not test is a row you WRITE DOWN.** Scaling the verification
   down is the user's call, never the run's. Handing over a list of four honest
   UNTESTED rows is a good outcome; handing over silence is not.

### VERIFY AGAINST THE CONSTRAINT, NOT A PROXY YOU CAN MEASURE EASILY

A check that cannot fail when the defect is present is not a check. Three of
these shipped on one project, each one reported as a pass:

| the question | the proxy I measured | what the proxy cannot see |
|---|---|---|
| is the weapon IN THE HAND | its lowest point vs the floor | a weapon floating a stud out to the SIDE - height is unchanged |
| did the UI change reach the game | the build printed success | the build wrote to `mockups/` and Rojo serves `src/StarterGui` |
| does the ability work | the swing animation played | the client animates on input; the server had rejected it |

**Write the check as the thing that must be true**, in the units of the thing
itself:

- a grip: the weapon's grip point IS the hand's origin. One 3D distance, and it
  is zero or the grip is wrong. `GRIP_ERR=0.000`.
- a synced file: the SOURCE in Studio contains the string you just wrote.
- an accepted action: the SERVER says it accepted it.
- damage: the VICTIM's own health bar moved.

**Then assert it in the code**, not only in the session. `FighterService`
computes the grip error at attach time and warns above 0.05 studs, so the next
regression announces itself in the Output window instead of waiting to be
noticed in a screenshot. A check that only exists in a transcript protects one
run; a check in the code protects every run after it.

**And when you generate a picture as evidence, LOOK at it.** A screenshot was
cropped, captioned "gauntlet on the fist, glaive held level" and sent, and both
weapons were visibly wrong in the image being captioned. Read your own evidence
before you attach a claim to it - at full resolution, zoomed onto the thing you
are asserting, not at thumbnail size.

### ATTACHING ANYTHING TO A BODY PART: HELD vs WORN, AND CHECK THE RIGHT ONE

Weapons, tools, carried items, armour, hats, backpacks - anything welded to a
limb - come in two kinds with **different geometric requirements**. Getting the
kind wrong produces something that is attached, passes a coincidence check, and
still looks broken. This cost three consecutive handovers on one project.

| kind | the requirement | example |
|---|---|---|
| **held** | the item's GRIP POINT coincides with the body part's origin, and the item extends away from it | sword, polearm, gun, torch |
| **worn** | the body part is INSIDE the item - the item CONTAINS it, so its centre sits on the part | gauntlet, glove, bracer, helmet, boot |

**Declare the kind per item.** Do not infer it. A gauntlet treated as "held" put
its wrist cuff at the hand and hung the whole item downward, so it dangled past
the fingertips beside the leg - and the grip-point check read a perfect 0.000,
because for a worn item the grip point is not the thing that has to be right.

**Build the transform from the part that is actually in the engine.** An
exporter's derived matrix describes the asset in the exporter's frame; the
importer may rotate it. On this project `grips.json` recorded a glaive as
(0.99, 3.02, 8.60) - long axis Z - while the shipped MeshPart measured
(0.99, 8.60, 3.02) - long axis Y. Only ONE thing survives that safely: a SCALAR
distance such as grip-to-centre. Take the axes from `Part.Size` and assert which
one is the length, rather than reading a column out of the derived matrix.

**A worn item must be BIGGER than the part, and it must be checked as a VOLUME.**
Two separate mistakes hide here and both shipped:

- *Size.* Armour sits ON TOP of a limb, so its cross-section has to exceed the
  limb's. The gauntlet shipped at 1.00 x 1.70 x 1.02 against an R15 arm whose
  cross-section is exactly 1.00 x 1.00 - a margin of ZERO. Its bounding box was
  flush with the arm and, because a fist mesh does not fill its own box, the
  visible armour was NARROWER than the limb. Derive the scale from the two parts
  in the engine and grow the item until it clears by a margin; never type it:

  ```lua
  local need = math.max((part.Size.X + 2 * MARGIN) / item.Size.X,
                        (part.Size.Z + 2 * MARGIN) / item.Size.Z)
  if need > 1 then item.Size = item.Size * need end   -- uniform, only ever grows
  ```

- *Check shape.* Asking whether the part's ORIGIN is inside the item is a
  point-shaped answer to a volume-shaped question - it passes while most of the
  limb hangs out. Test all EIGHT CORNERS of the part.

**Assert the requirement in code, at attach time, per kind:**

```lua
if style == "worn" then
    -- EVERY CORNER of the part must be inside the item, not just its centre
    local half, reach, worst = item.Size / 2, part.Size / 2, 0
    for _, sx in { -1, 1 } do for _, sy in { -1, 1 } do for _, sz in { -1, 1 } do
        local c = c0:PointToObjectSpace(Vector3.new(sx * reach.X, sy * reach.Y, sz * reach.Z))
        worst = math.max(worst, Vector3.new(
            math.max(0, math.abs(c.X) - half.X),
            math.max(0, math.abs(c.Y) - half.Y),
            math.max(0, math.abs(c.Z) - half.Z)).Magnitude)
    end end end
    if worst > 0.01 then warn(...) end
else
    -- the grip point must BE the part's origin
    local grip = (part.CFrame * c0 * CFrame.new(0, -gripToCentre, 0)).Position
    if (grip - part.Position).Magnitude > 0.05 then warn(...) end
end
```

**A WORN ITEM MUST HIDE THE LIMB IT REPLACES, AND ONLY A SCREENSHOT PROVES IT.**

Growing the item is not enough. A gauntlet mesh is an OPEN RING at the cuff, and
an R15 hand is a solid 1.00 x 0.30 x 1.00 slab - so the slab shows THROUGH the
opening no matter what. Proved by sweeping five offsets at two scales with a
bright green hand proxy inside the real mesh: green above the cuff at negative
offsets, green below it at positive ones, never covered at any combination.

**And hide EVERY limb it covers, not just the one it is welded to.** The
gauntlet is 2.20 studs tall and reaches well up the forearm, so hiding only the
hand left the LOWER ARM running straight through it. Which limbs those are is
MEASURED - the fraction of each limb's volume inside the item - never listed:

```lua
for _, limbName in ARM_CHAIN do                    -- hand, lower arm, upper arm
    local limb = character:FindFirstChild(limbName)
    if limb and coveredFraction(limb, item) >= 0.85 then limb.Transparency = 1 end
end
```

On an R15 arm that hides the hand (100% covered) and the lower arm (90.5%) and
leaves the upper arm (0%) alone, so no gap opens at the elbow. Restore the whole
chain whenever the item is removed or swapped, or a later sword inherits an
invisible arm.

**The coverage rig - build this, it takes one minute and it is the only honest
check.** In EDIT mode, away from the map:

1. build proxy parts at the REAL limb dimensions, measured from a running
   character (`RightHand`, `RightLowerArm`, ...), and colour the covered part a
   colour that cannot occur in the scene - bright green, magenta;
2. colour the neighbouring limbs skin tone, so an uncovered FOREARM does not
   read as a failure when only the HAND has to be covered;
3. clone the real mesh, apply the real transform, and lay out several offsets
   and scales side by side in one shot;
4. point the camera at them and `capture_screenshot`.

**Any proxy colour visible is a protrusion.** That is a pixel fact and nothing
else in the pipeline can produce it: bounding-box containment cannot see a mesh
with a hollow cuff, and a corner test cannot either. Both pass while the limb
pokes out.

This loop runs in edit mode in seconds, needs no playtest, no round timer and no
window juggling - which is the difference between iterating four times in a
minute and shipping the wrong answer three times over an afternoon.

**And know what the assertion does NOT cover.** It proves the item is ATTACHED
correctly. It says nothing about whether it is POSED sensibly, because that
depends on the animation the limb is in. Roblox's default idle holds the arms
straight down, and from that pose no transform can make a weapon look gripped by
a posed hand - the best available is "hanging plausibly". If a fighter needs to
look like it is holding something, that is a per-fighter IDLE ANIMATION, and it
is a separate piece of work from the grip.

**The verification, in this order, every time:**

1. compute the per-kind assertion and print it (`GRIP_ERR=0.000`, or
   `hand is inside the item`);
2. put the camera ON THE BODY PART, close, side-on, with nothing else in frame -
   not a wide shot of the character, where a hand-sized error is a few pixels;
3. look at that image at full resolution before claiming anything about it.

Step 2 is not optional. Every wrong version of this shipped after a wide
screenshot in which the defect was three pixels across and the numbers looked
perfect.

### VALIDATING A WEAPON IN A HAND: BUILD THE POSE STRIP FIRST

Every wrong weapon this project shipped passed a numeric check, and every one of
them was signed off from a wide screenshot in which the defect was three pixels
across. The fix is not more checks. It is one instrument, built before the first
weapon is welded, that answers all of the questions at once and costs a single
screenshot per run.

**THE POSE STRIP.** In EDIT mode, away from the map: N real R15 rigs in a row,
each frozen at a different time through one clip, each carrying the weapon welded
by *the shipped grip code*, with a marker on the hand and the camera side-on.
One screenshot shows the whole animation. It runs in about four seconds, needs no
playtest, no round timer and no window juggling, and it can be re-run after every
change to a constant. Build it once in your project (for example `src/server/Dev/PoseStrip.luau`); nothing in this pack ships one, so the numbers below are the spec.

```lua
require(SSS.Server.Dev.PoseStrip:Clone())({
    weapon = "Glaive", clip = "M1_A", count = 6,     -- an animation
    weapons = { "Katana", "Glaive" },                -- or all fighters, one pose
    sweep = { {1,0,0}, {3,0,0} },                           -- or candidate grips
    poseSweep = { { RightLowerArm = {90,0,0} }, ... },      -- or candidate stances
})
```

It prints, per cell:

| number | what it catches | target |
|---|---|---|
| `gripErr` | distance from the hand to the handle LINE | < 0.05 |
| `through` | samples of the handle line inside a limb that is not the hand | 0 to 2 of 25 |
| `pitch` | degrees the weapon points above horizontal | the pose you chose |
| `reach` | how far along the character's facing the tip sits | the pose you chose |

Six things that make it work, each of which was a silent failure first:

1. **It requires the same module the game does.** The grip construction lives in
   `Shared/Grip.luau` and both the strip and the live service call it. A check
   that runs its own copy of the maths is a picture of something the player never
   sees.
2. **It requires a CLONE of that module.** `require()` is cached for the Studio
   session, so after an edit the strip keeps welding with the old code and shows
   a fix that is not there. Clone the folder, require the clone, destroy it.
3. **It poses the rig by hand, down the joint tree.** Writing a pose into
   `Motor6D.C0` or `.Transform` does nothing in edit mode - the joint solver is
   physics and physics is not running - and a rig from
   `Players:CreateHumanoidModelFromDescription` has **no Motor6Ds at all** there
   (measured: motors = 0; the Humanoid builds them on spawn). Read the joints
   off the `RigAttachment` pairs and set every CFrame yourself:
   `child.CFrame = parent.CFrame * parentAtt.CFrame * pose * childAtt.CFrame:Inverse()`,
   everything anchored. Both mistakes produce N identical rigs in the rest pose
   while every number printed looks healthy.
4. **Leave the weapon's TEXTURE ON while the grip is in question.** Flooding it
   with a colour separates a pale blade from a pale arm, and it is worth having
   as an option - but it also erases the only cue that says which end you are
   holding. One flooded strip signed off a katana that a live playtest
   then showed being held by the blade: a flooded sword looks identical either
   way round, a textured one has a red grip and a gold guard. Flood only for a
   silhouette question, never for a grip question.
5. **It draws the cell index into the shot.** The camera looks down -X, so
   screen-right is -Z and the cells appear in the OPPOSITE order to the list that
   made them. A bar of `i + 1` studs at each rig's feet, countable at a glance.
   Without it a candidate gets credited with its neighbour's silhouette.
6. **It uses a long lens pulled back, not a wide one up close,** and frames low
   enough to include the weapon. At FOV 70 a five-stud character is eighty pixels
   tall and a hand-sized error is invisible. FOV 30 and back off.

#### The two things the strip cannot tell you, and what does

**Which end is the handle.** Every candidate grip that puts the hand somewhere on
the weapon's long axis scores a perfect `gripErr` - the line runs the whole
length, and both ends are on it. One game shipped a katana held *by the blade,
pommel in the air*, reading 0.017 studs of grip error the whole time.

**Do not try to infer it from the shape. Two heuristics were tried and both
failed on a weapon the other one handled:**

- *"the widest feature is the business end, so the hand goes on the far side of
  it"* - true for a glaive, whose axe head flares at the top; FALSE for a katana,
  whose widest feature is the TSUBA, the guard, which sits against the hand.
- *"a tip is an outlier against the median width, a butt is not"* - true for the
  glaive (butt 0.25, head 2.64, median 0.25); FALSE for the katana, because the
  blade TAPERS: the profile runs `0.34 0.34 0.34 [0.52 guard] 0.26 ... 0.17 0.04`
  and the tapered tip sits CLOSER to the median than the handle does.

**Judge a shape by a landmark, not by an extreme.** State the handle end per
weapon, verified once from a picture with the weapon's real TEXTURE showing - a
red grip and a gold guard are unmistakable - and make an unlisted weapon warn
rather than guess. It is one line of data per weapon and it cannot be got wrong
silently.

**And judge the direction only AFTER the end is right.** The katana's quarter
turn was first "verified" against the Blender sheet in a build that was holding
the sword by the blade, so every silhouette compared was of the wrong object. It
had to be redone from scratch.

**The handle is not the bounding-box axis.** `MeshPart.CFrame` is the centre of
the BOX. A glaive measured 0.99 x 8.60 x 3.02 - three studs deep only
because the axe head flares sideways at the top - and the shaft runs along one
EDGE. Rays across it hit material only at local Z 0.75 to 0.91 along the grip,
while at the blade end they span the full -1.36 to 1.36. Putting the hand on the
box's centre axis put it **0.83 studs off the shaft**, which read exactly as "the
character is not grabbing it" while every containment check passed. Probe for the handle's
real lateral offset and slide the weld by it.

### DIRECTION FROM THE ANIMATOR. POSITION FROM THE MESH. NEVER A REST ANGLE IN CODE.

The two halves of a grip fail differently and are fixed from different places.

- **Direction** is the animator's decision. Take it from the derived grip - the
  matrix measured in the same Blender scene the contact sheets were rendered
  from - and let nothing in code override it.
- **Position** is geometry. Construct it so the handle end lands on the hand.
  Do not take it from the derived translation, which describes the weapon's
  centre in a frame the imported part is not in.

**A rest angle invented in code is the single most expensive mistake in this
build.** It rotates the weapon in the HAND's frame, so every authored swing then
renders with the blade somewhere the animator never put it: One game's glaive swung through `M1_A` with its head in the air while the Blender sheet for that
same clip brings the head down, leading. It looked defensible - the weapon
tracked the hand, the grip point was exact, the rest pose read well - and it
quietly broke all eleven clips. The complaint it produces from a player is that the
weapons do not rotate properly during the animations, and no amount of staring
at the weld will find it, because the weld is not where the error is.

**The derived rotation arrives rotated, and it is NOT the GLB importer.** That
was three separate explanations on this project and all of them were wrong. It
arrives rotated because the animation specs rotated the GRIP BONE by a different
amount per weapon when they built each prop - one glaive spec used
`grip_bone.rot = [0,0,0]` and the katana's `[-90,0,0]` - and that rotation is baked
into the derived matrix. **Carry `grip_bone.rot` through to the engine and undo
exactly it.** One line, derived from data you already have, no per-weapon
constant to verify, and it is the difference between a polearm carried head-up
and one dragging its blade at the wielder's feet.

**When the metric and the reference disagree, the reference wins.** The
through-the-body count ranked a katana held straight out in front at 0 and the
authored 45-degree low guard at 2. It is a good metric for "is the pole through
the character's arm" and it is not a substitute for what the animator drew.

### LOOK UP HOW THE WEAPON IS REALLY HELD. BEFORE, NOT AFTER.

**This is a research step, and it comes before you choose any angle.** Geometry
that satisfies every check can still be plainly wrong, because "held correctly"
is a fact about that weapon class, not something to infer from a matrix - and the
person looking at your build will see it in one second.

**Do not use your own contact sheets as the reference for what looks natural.**
They are the reference for what the ANIMATOR intended, which is a different
question, and if the weapon was authored wrong they will confirm the error. On
this project the Blender sheet showed the glaive with its head down at the hip,
the game matched the sheet exactly, and the verdict was that the polearm
was completely upside down. It was. Both were.

What to establish for each class, from actual references, before welding:

- **Polearm / glaive / naginata / spear.** **The head is UP.** Shouldered,
  planted butt-to-ground, or held at a guard with the head forward and above the
  shoulder - never hanging at the wielder's feet. In photographs of naginata
  practitioners the blade leads at chest height or higher; in one-handed carries
  it rides up over the shoulder. Target roughly +55 to +75 degrees above
  horizontal for a one-handed carry.
- **Sword.** Angled up and forward from a LOWERED hand, around +35 degrees. The
  hand belongs near the hip, not out in front: if the arm is held forward with
  the elbow bent, the blade continues the line of the forearm and the whole thing
  reads as a lance. Measure the wrist angle - "straight out of the hand" is
  literally 180 degrees between forearm and blade, and it is the single most
  common way a sword idle goes wrong.
- **Fist weapon / gauntlet.** Worn, not gripped: centred on the hand, pointing
  down the fingers, covering the limbs it swallows. The idle is a brawler's
  guard, both fists up, not a hanging arm.

Sources:
[Naginata](https://en.wikipedia.org/wiki/Naginata),
[naginatajutsu practitioners, Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Naginatajutsu_no_5%C2%B0_Torneio_Brasileiro.jpg),
[Glaive](https://en.wikipedia.org/wiki/Glaive),
[Polearm guard stances](https://gabebzelda.wixsite.com/blog/post/perfect-polearm-part-1)

### THE REST POSE IS AN IDLE CLIP. AUTHOR IT WITH THE FIRST WEAPON, NOT LAST.

Roblox's default idle holds the arms straight DOWN. No weld rotation makes a limp
downward hand look like it is gripping, so the first instinct is to tilt the
weapon in the weld - and that is the mistake above, which breaks every authored
clip to fix the one pose nobody animated. **Author an Idle instead.** Then the
weld angle is zero, the weapon is held because the HAND is holding it, and the
rest pose is tuned by moving the ARM.

Two things make this cheap:

- **Author it in the engine's joint space, not in Blender.** An idle is one
  static stance plus a breath. Writing it as R15 joint angles skips the export,
  the axis conversion and the import, and it is validated in the same pose strip
  that validates everything else - which renders the real rig with the real grip,
  and is better evidence than a Blender render anyway.
- **Start from the pose the other clips already end on.** Every attack in this project returns to the same neutral stance at its last keyframe. Building the
  idle on that stance makes the blend in and out of an attack seamless for free.

Then **sweep the arm, not the weapon**, and sweep it against numbers the strip
prints: the weapon's `pitch` above horizontal, how low the `hand` sits relative
to the hip, and the `wrist` angle between forearm and weapon.

```
Katana     arm at the side, hand at the hip, RightHand 120 -> blade +38 up-forward
Glaive     same hanging arm,                 RightHand 140 -> head  +57, well up
Gauntlets  a brawler: both fists up in a guard, not hanging
```

**ONE CLIP PER FIGHTER, not one shared clip.** With the authored grip the
weapon's angle is a consequence of the arm, and a sword, a polearm and a pair of
gauntlets are not carried the same way. A single shared stance was tried first:
it put the katana straight out along a raised forearm - `wrist = 180`, the lance
look - and no single set of angles fixes all three at once.

Priority `Idle` and looping, so Movement (walking) and Action (attacks) both
override it on their own.

### THE REFERENCE CHECK BELONGS AT THE BLENDER STAGE, NOT AFTER IT

Everything in the three sections above is about catching a wrong weapon pose in
the ENGINE. All of it is a backstop. **The place a wrong pose is cheap is the
animation stage, before a keyframe is authored** - and once it is authored wrong,
every later check confirms it rather than catching it, because every later check
measures agreement with the authored clip.

That is not hypothetical. A glaive was authored head-DOWN in Blender. The mesh
stage, the grip derivation, the engine weld and the pose strip then all did their
jobs perfectly: the game reproduced the authored grip exactly, grip error 0.000,
zero samples of the weapon inside the body, silhouette matching the contact sheet
frame for frame. It shipped a polearm carried upside down, and a human spotted it
in one second.

So the animation stage must, **before authoring**:

1. **Search for how that weapon class is really carried and used** - photographs
   of practitioners, not concept art and not other games;
2. **write the answer into the spec as `_intent`**, as a sentence about the
   weapon ("head up, shaft crossing the lead shoulder");
3. **judge its own contact sheet against that sentence**, not against itself.

`roblox-animation` carries this as step 3a and the corresponding rule in step 4.
The orchestrator's job is to refuse an animation deliverable that has no `_intent`
naming the carry, because that is the only evidence that the question was asked.

**A CONTACT SHEET IS NOT A REFERENCE FOR "NATURAL".** It proves the render
matches the spec. Treating it as ground truth for how a weapon is held is how the
error above survived four stages.

### AN AUTHORED CLIP BREAKS THE CLIPS YOU DID NOT AUTHOR

Roblox's default `Animate` script plays idle, walk, run, jump and fall at **Core**
priority. Anything authored and played at `Idle` or above **masks them on every
joint it poses**. A full-body idle loop - the correct fix for a character standing
holding a weapon - therefore stops the legs moving when the player walks, and it
does so on ONLY the character that has the custom idle, which makes it read as a
problem with that character's weapon.

Author the idle at `Core`, or leave the legs out of it, or author the locomotion
set too. Then **check it per character in a playtest: stand, walk, run, jump,
land, watching the LEGS.** Add a `locomotion` row to the pre-handover matrix, one
per playable character. No static check can see this - both clips are correct on
their own, and the defect exists only while they play together.

### UI: NOTHING TOUCHES, CENTRED MEANS MEASURED, NO BOX ROUND A BUTTON

Three defects a player names in one second and no property-tree check can see.
`roblox-ui` enforces all three in `verify_ui.py`; the orchestrator must not accept
a UI deliverable that has not run it.

- **Elements must never touch.** 8px minimum between siblings at the reference
  resolution. Overlap is a failure. Anything deliberately on top says so
  (`"overhang": true`), so an unexplained overlap is always a bug.
- **Centred is a measurement.** Compare the rendered centre against the parent's.
  A `0.5` scale position with no `0.5` anchor lands the element half its own size
  off centre and looks almost right.
- **No frame draws a box around its child.** A container that only positions
  something must be transparent; an opaque one hugging a single child within 6px
  is the classic box-around-the-button defect.

Judge these from the RENDERED page at the real resolution. A mockup is drawn from
the same numbers as the layout, so it agrees with the layout by construction -
including when both are wrong.

### THE RUN HAS A TOKEN BUDGET AND IMAGES SPEND IT OVER AND OVER

**Nothing in the verification sections above becomes optional here.** A weapon
held by the blade shipped once already. What changes is the MEDIUM: the checks
run on numbers, and a picture is spent when a number says to, or once at
sign-off. A run that dies at stage 8 because it spent its budget looking at
stage 4 has verified nothing.

**The cost model, because it is not intuitive.** Input dominates, and it is not
linear: every tool call re-sends the whole conversation, so a run costs roughly
(number of calls) x (average context). Two consequences that decide how to work:

- **An image costs its tokens ONCE and then again on every later call in that
  window.** A screenshot is ~1.7k tokens; read at call 100 of 300 it costs
  1.7k x 200 = **340k**. This is the single biggest lever in the pipeline.
- **A number is free by comparison.** A verdict line is 20 tokens and it is the
  same evidence, provided the tool states the band and judges itself.

**The rules:**

1. **Every verification tool returns a VERDICT, not an artifact.** State what
   correct is as numbers, judge against them, answer `PASS` or `LOOK - <reason>`.
   `PoseStrip` does this via `Shared.Core.PoseVerdict`, and the bands are covered
   by `lune run test` so they cannot quietly drift. `verify_ui.py` already worked
   this way. **Then iterate on the text and spend the screenshot on LOOK or on
   sign-off.**
2. **State the POSE target for the clip, not just the universal checks.** A grip
   can be geometrically perfect and still be a lance - `wrist=180` and
   `pitch=+15` describe that exactly. `expect = { { "pitch", 20, 60 }, { "wrist",
   0, 160 } }` turns "does it look natural" into something that fails in text.
3. **Crop and scale before reading any capture.** A full 1928x1040 viewport is
   ~1.8k tokens; the same subject cropped to 800x400 is ~430. Four times cheaper
   on the read AND on every re-send. Never read a full-screen grab to inspect
   something hand-sized.
4. **Never `cat` a generated data file.** One dump of a keyframe builder cost
   ~20k tokens in a single call on this project and answered a question that
   `grep -c` would have answered for 50. Read a line range or grep for the shape.
5. **Batch probes into one call.** One `execute_luau` returning a table beats six
   returning one value each, and the gates run as one chained command. Sweep N
   candidates in ONE strip, not N runs - that is what the sweep modes are for.
6. **In fan-out, images must never cross back to the parent.** A worker looks at
   its own contact sheets and returns numbers plus a verdict. A worker that ships
   its render up to be judged has re-imported the exact cost the split was
   buying, which is why the workers that produce visuals run on a model that can
   judge them.
7. **The 30-minute stall rule is also a cost rule.** A dead end does not just
   waste its own calls; it sits in the context and is re-sent by every call after
   it. Take the pre-authorised fallback and move.
8. **DRIVING STUDIO'S UI BY SCREENSHOT IS THE MOST EXPENSIVE WAY TO LEARN
   ANYTHING. BUDGET IT AT FIVE CALLS.** Every click needs a screenshot to aim and
   another to confirm, and each of those is re-sent forever after. Measured
   2026-09-09: about twenty round trips went into hunting for Studio's Play
   button, Stop button and Output panel, against a Studio that was wedged and
   could not have started a playtest whatever was clicked. **If five calls have
   not achieved the UI action, stop clicking and change method** - keyboard
   (`shift+F5` stopped a playtest that clicking Stop would not), an MCP call, or
   restarting Studio. Prefer `execute_luau` returning a table over any number of
   screenshots: it is a hundred times cheaper and it cannot be a stale frame.
9. **A screenshot you cannot prove is fresh is worse than no screenshot.** It
   costs full price and yields a confident wrong answer. See the stale-frame
   rule above; put a changing witness in the frame or do not read it.

**THE CHEAP-VERIFICATION LADDER. Always start at the top, and only descend when
the rung above genuinely cannot answer the question.** The first rule of this
skill stands without exception - the run does not stop - so when a check is
blocked or expensive, the move is to climb this ladder, never to hand back.

1. **A static check on files. Effectively free, and it catches real bugs.**
   `rojo build`, `lune run test`, `selene`, a grep of the shipping tree for an
   asset id. A twenty-line Python gate found four dead HUD labels that a PNG
   mockup, a layout verifier and 53 specs had all passed. Write the gate; it is
   cheaper than the screenshot that would have found the same thing, and unlike
   the screenshot it protects every run afterwards.
2. **One `execute_luau` returning a TABLE.** ~200 tokens, one call, and it cannot
   be a stale frame. It answers: does this asset load, how many bones, what size,
   is it in the tree, how many of them are there, what is selected. **Measured:
   one probe confirmed all four skinned creatures loaded with 19 bones each and
   sizes matching Blender exactly - after ~20 screenshots had failed to answer
   it.** Batch every question into that one table.
3. **A rendered artifact judged by a script**, returning `PASS` or
   `LOOK - <reason>`. Iterate on the text.
4. **One cropped screenshot with a freshness witness in frame.** Last resort,
   spent on a `LOOK` or at sign-off. Never a full-screen grab to inspect
   something hand-sized.

**And when the TOOL is the thing that is broken, reset it rather than fight it.**
Studio wedged, the plugin bound to a stale DataModel, a playtest that will not
stop - restarting Studio costs a handful of calls. Twenty screenshot-bearing
clicks aimed at a Play button that could never have worked cost far more and
taught nothing.

**Measured on this project:** judging a weapon in a hand used to take ~35
iterations of start-playtest, burst-capture 56 frames, build and read contact
sheets - roughly 20 calls and several images each, every image re-sent for the
rest of the window. On the numbers-first loop the same work is one
`execute_luau` and one line of text per iteration, with a single screenshot at
the end. That is the difference between millions of tokens and a few hundred
thousand, for **strictly more** checking than before: grip error, through-body
count, weapon pitch, hand height and wrist angle, on every cell, every run.

### VERIFY EVERY GENERATED ASSET IN THE ENGINE, NOT ONLY IN ITS OWN TOOL

An asset can be perfect in Blender and wrong in Roblox, because the transfer
changes axes, scale and parenting. Measured: a grip DERIVED correctly in Blender,
whose contact sheets showed the sword sitting properly in the hand, put the blade
through the floor in game - the derivation was right and the axis assumption
across the glTF import was not. The animation worker had even flagged that exact
assumption as untested.

So for every asset class, the run must see it **in the engine, on a character,
mid-motion**:

- **weapons and anything else welded to a limb**: see "ATTACHING ANYTHING TO A
  BODY PART" above - declare held vs worn, assert the right constraint, and put
  the camera on the body part. Attached, at the right offset AND the right
  angle, at rest and at the top of a swing arc. Roblox's default idle hangs the arms down, so a long
  weapon needs a rest pose or a tilt or it clips the floor.
- **animations**: playing on a real character with the real weapon, not the bare
  rig. Judge from frames.
- **VFX**: actually firing. **Grep the game for every effect name in the
  manifest** - on this project FOUR of eleven were referenced by nothing,
  including both always-on effects, so a solo playtest showed no effects at all
  and the reasonable conclusion was that VFX were broken. They were never called.
- **UI**: at the real viewport size, in PLAY, with a character alive.

### THE GAME PLAN COMES BEFORE THE CODE

**Stage 2a.** 23 sections - overview, pitch and USP, the 0/5/30-minute concept,
player experience, audience, market, mechanics, progression, content, world,
story, UI/UX, tutorial, art direction, audio, technical architecture, data
saving, security, multiplayer, monetisation, economy, retention, social. Each is
**answered or explicitly declined with a reason**, and `validate.py` fails on any
that is missing or a stub. The full checklist is `references/game-plan.md`.

Declining is a first-class answer, and most prototypes will decline a third of
the list - the scope law here is one core loop, no shop, no datastore. What is
banned is SILENCE. A section nobody considered and a section deliberately cut
look identical from outside, and that is the same ambiguity that let three stages
ship as `skip` under a green gate.

`content`, `world`, `art_direction` and `audio` are where the asset plan below
comes from, which is why they are not prose for a document nobody reads.

### PLAN THE ASSETS BEFORE BUILDING ANY OF THEM

**Stage 2b, and nothing downstream runs without it.** Before the first line of
code, enumerate what the game NEEDS - not as stage names, but per entity:

```json
"asset_plan": [
  {"entity": "Knight", "needs": [
    {"stage": "meshes",    "name": "KnightSword", "why": "visibly armed; the tier the player fights toward"},
    {"stage": "animation", "name": "KnightSwingA",     "why": "attack"},
    {"stage": "animation", "name": "KnightSwingB",     "why": "alternates with A so a fight is not one looping frame"},
    {"stage": "vfx",       "name": "KnightSlashTrail", "why": "reads the swing arc at distance"},
    {"stage": "sfx",       "name": "knight_swing",     "why": "the swing needs a sound or the hit lands silently"}
  ]}
]
```

Every row carries a **why**. That is not decoration: the reason is what makes an
unbuilt asset an obvious hole three hours later, when the row is still sitting
there unmatched.

`validate.py` requires `asset_plan`, checks every row names a real stage, an
asset and a reason, and **at handover reconciles every planned name against that
stage's manifest.** A stage can be `done`, its artifact can exist, and the
Knight's sword can still be missing from it - that is now a FAIL.

**Why this is the root fix, and the `skip` check was only the symptom.**
Measured 2026-09-02: a run shipped without meshes, animation or VFX, and every
gate agreed. The skip check was added, and it would have caught that particular
run. But it would not have caught a run that built *three of four* swords, or one
that gave every enemy the same single attack animation. The deeper fault was that
**nothing ever wrote down what the game needed**, so "meshes" was an activity
that could be declined rather than four named swords that would visibly be
absent. A pipeline that lists only stage names cannot tell a skipped stage from a
finished one, and cannot tell a half-finished stage from either.

Plan first, and skipping stops being a decision anyone can make.

### JUDGE AN ASSET IN THE CONTEXT IT SHIPS IN

An animation is not a rig moving. It is a rig moving **holding the weapon the
game will actually put in its hand**, and the two are not separable: a grip
offset that reads fine in a static pose can put the blade through the forearm at
the top of a swing arc.

`anim_render.py` renders the bare rig, so every animation this toolchain has ever
produced was judged without the prop. That is how a hand-typed `Tool.Grip`
survived: nothing in the pipeline ever drew the sword and the arm in the same
frame.

Two consequences, both required:

1. **Build the weapon into the animation scene**, positioned exactly as the game
   will position it, and render every frame with it attached. A contact sheet of
   a swing without the sword is a contact sheet of the wrong thing.
2. **Derive the in-game grip from that scene, never type it.** The offset you
   verified in Blender is the offset that ships, exported as data. A typed
   `Tool.Grip` is the same class of mistake as a typed mesh bound, which drifted
   47% on this project.

**A playtest screenshot is one frame.** It cannot show you a swing. The contact
sheet and the GIF are the artifacts that can, which is why they exist and why
somebody has to actually look at them.

**The write boundary.** Workers write files. One thread does every
`execute_luau`, `insert_asset`, assembly and publish. Enforced by the worker tool
allowlists, not by asking politely.

**A stage is done when the GAME USES ITS OUTPUT**, never when it produced
files, and never when a preview looked right.

That is stricter than it sounds and it is the rule this pipeline broke first. A
build once shipped with three empty ImageLabels in its HUD while every gate was
green: the icons were generated, cut out, visible in the mockup PNG,
`validate.py --stage-gate` passed because the files were on disk, and the
contract's label names were confirmed present in the emitted tree. Nobody had
uploaded them, so the shipped `.model.json` carried `Image=""`. In the same
build `CoinService` cloned a Cylinder while a finished, uploaded coin mesh sat
unused, because nothing had created the template it looked for.

`scripts/verify_wired.py` is the gate for exactly this, and it is **stage 10b,
before handover**. Run it in both passes - the static one reads the emitted
instance files, the live one probes the assembled tree through `execute_luau`
and catches what files cannot show: script-built instances, place-side installs,
and anything Rojo silently failed to apply. The counts are part of the check, so
a probe that finds none of an expected class fails rather than passing quietly.

**A stage is also done when its own exit criterion passes**, which is the
narrower test. `BUILD.md` in every new game carries the criterion for each stage. The
ones that matter: the map prover returns PASS and not UNVERIFIABLE; the mesh
manifest lists *measured* bounds; sfx roles filled equals roles requested;
`check.py` green on all four gates.

---

## Running it

**FAN OUT THE ASSET BLOCK. This is the default now, and it was earned.**

Stages 4-9 run as parallel `roblox-asset-*` workers. Stages 0-2b and 10-12 stay
on one thread. Wrap the run in the orchestrator's ledger either way:

```bash
python ~/.claude/skills/roblox-build-orchestrator/scripts/run_log.py init --run my-game --mode fanout
```

| Stage | Worker | Model |
|---|---|---|
| 4 map | `roblox-asset-map` | **opus** |
| 5 meshes | `roblox-asset-mesh` | **opus** |
| 6 ui | `roblox-asset-ui` | **opus** |
| 7 animation | `roblox-asset-anim` | **opus** |
| 8 vfx | `roblox-asset-vfx` | **opus** |
| 9 sfx | `roblox-asset-sfx` | haiku |

The tiering rule: **if a human will LOOK AT what the worker produces, the worker
has to be able to judge it.**

The tempting rule is "a gate can check this stage, so it can run cheap" - and it
is wrong, because gates catch CATEGORICAL failures, not quality. A gate
that refuses a map built from boxes has nothing to say about whether the props
you generated instead look good. Poor-looking trees and rocks were the
verdict that ended a map stage which passed all 16 prover checks.

And the fan-out economics point the same way. The saving comes from images
staying INSIDE the worker - contact sheets, paint sheets, UI mockups, orientation
sheets are expensive and never leave a context once read. A worker that cannot
judge its own render has to ship it to the parent to be judged, which re-imports
the exact cost the split was buying. So the model that looks at the sheet must be
the model that can judge it.

That covers map, meshes, UI, animation and VFX - everything a player sees. Sound
stays on haiku because nothing in this pipeline can hear: sfx is chosen by
listing name and measured duration, which is search-and-record work, and a human
still has to listen before launch. Market research stays cheap because it gathers
and cites, while the genre decision it feeds is never delegated at all.

Most of the saving does NOT come from tiering anyway. Context isolation is the
larger half and applies at every tier, so a nearly-all-Opus fan-out still captures
most of the win. Raise a worker rather than ship a subtly wrong asset.

**Why, measured 2026-09-02 on a solo run of the whole pipeline.** The reason is
not wall-clock - that was worth about thirteen minutes waiting on a GPU. It is
token cost, and it has two independent halves:

1. **Context.** Every tool call re-sends the whole conversation, so in one long
   window the *n*-th call carries everything before it and total cost grows
   closer to quadratic than linear. By the end of that run, one-line Studio
   probes were dragging the map prover, the UI stage and every render along with
   them. A worker's eighty interior calls cost the parent one report instead.
   Images are the sharpest case: contact sheets, paint sheets and screenshots are
   expensive, never leave a context once read, and re-send forever. In a worker
   they stay in the worker.
2. **Model tier.** The per-agent models above already existed and went entirely
   unused, because tiering only applies to work running inside a subagent. That
   run did market research and sound sourcing on Opus. Both are haiku work.

**What fan-out does NOT buy, and do not pretend otherwise.** Five of the six
defects in that run's mesh stage lived at the **seam between stages**, not inside
one: a mesh built as a blade when the concept was a whole sword, an unhidden Neon
part left inside the finished mesh, a texture that attaches to nothing, a number
passed where a Content string belongs. A worker in isolation produces four
correct meshes, returns a clean manifest, and every one of those still ships.
Fan-out finds them in parallel; it does not find them.

So two rules make the handoff safe, and neither is optional:

- **Workers hand back artifacts and measurements, not adjectives.** A manifest
  with measured numbers is a fact; "textures look right" is a claim. The cheaper
  model does the work, this thread checks the numbers - that is the whole deal.
- **Workers report the defects they hit, not just the output.** One that quietly
  fixes six things and reports "done" has destroyed what the integrator needed.

### STAGE 9b: THE INTEGRATION PASS

Fan-in is not the end of the asset block. On one thread, and never delegated,
walk **every cross-stage dependency the asset plan named** and check the pair
together:

- the weapon a rig holds, posed mid-swing - not the rig, and not the weapon
- the effect attached to the thing that moves, at the scale it ships at
- every generated id actually resolving in a live tree, not merely recorded

The asset plan is what makes this possible: it wrote the seams down before any
worker started, so this pass has a list rather than a hunch. Without a plan,
fan-out only multiplies workers who each believe they are finished.

Bracket each stage with `run_log.py start/end`, log every intervention as it
happens, and finish with `run_log.py report` and `run_log.py decide`.

The division of labour between the two skills: **this one defines the pipeline,
the orchestrator times and logs it.** Do not put stage logic in the orchestrator
or ledger logic in here.

Stage-by-stage commands, with the exact input each skill wants and the exit
criterion for each: `references/pipeline.md`.

Which MCP server to connect, what it can and cannot do during Play, and the
known failure modes with their dates and fixes: `references/mcp.md`. Read
it once before the first run - two of those failures are open bugs with no fix,
and one of them silently turns the server off after a Studio update.

**Delegating to another agent or tool does not fix a cost problem caused by
method.** Costed on one project: splitting the run across a second coding agent
would have prevented NONE of the four things that actually cost that run -
Studio screenshots, a wedged Studio, five discarded artifacts, and art built
before the loop was verified. It would only have removed cost from stages that
were already cheap, and charged a coordination tax back in review, integration
and debugging code you did not write. Fix the method first.

**Safeguards for any delegated worker, including this skill's own subagent
fan-out.** A worker that dies silently is the `skip` failure wearing a different
hat. Judge a delegated stage by a manifest that validates, never by files
appearing or by an exit code; write to temp and move atomically so a partial
artifact never passes for a finished one; time-box then take the work back; and
check the worker is ALIVE before waiting on it - a dead worker and a slow one are
indistinguishable, and the difference is a wasted timeout.

**When the infrastructure breaks mid-run, repair it rather than asking**:
`references/recovery.md` plus `scripts/recover_mcp.py`. The MCP half is proven -
a real dead connection was diagnosed, repaired and verified with no human input
on 2026-08-30. The governing rule for all screen driving is there too: never
click a coordinate from a frame you have not just re-taken, and never accept a
screenshot as proof - verify through a channel that is not the screen.

---

## What this skill never delegates

The design decisions. Every one of them, including which genre, what the core
loop is, and what is out of scope - not because a subagent could not draft them,
but because those calls are the judgment the whole run depends on, and a worker
that makes them returns a decision with no reasoning the integrating thread can
check.

Also never delegated: verification of any worker's report against the artifact
it points at. A worker saying a mesh is under budget is a claim. The manifest
with a measured number is a fact. When two reports disagree, open the artifact
rather than averaging them.


---
## Reference Module: `game-research`

# game-research

Turn "look at how game X does it" into a dated, sourced study the whole project can reuse: a references folder of
clean stills, strips, transcripts and wiki originals, plus a vault note whose every claim points at a file and a
time. If a study of the game exists already (`vault/References/`), read the latest one and do a delta, not a redo.

## Ground rules
- **Reference only by default.** Other games' assets, IDs and code are for analysis; we make our own. Using
  something directly is the user's call per asset.
- **Games change weekly.** Every finding carries a date and a status: `permanent`, `event: <name> (dates)` or
  `unknown`. A loop that exists only in a holiday event is not the core loop.
- **Observed vs inferred.** Write what a frame or a page shows; mark guesses as guesses. Prices and player counts
  are snapshots: date them.

## Tools (write them the first time in `.claude/skills/game-research/scripts/`; run with `python -I`)
Needs Python, `yt-dlp` and `ffmpeg`. No logins or cookies anywhere.

| Script | What it must do |
|---|---|
| `roblox_game.py "<name>"\|<place/universe id>\|<url> <dir>` | From Roblox's public web APIs (games, game passes, developer products, badges, thumbnails): page stats, description (often the update log), every pass and product with its price and creation / update dates, badges with dates and award counts, icon and screenshots. Writes `game.md` (products grouped into families, a content timeline from creation dates) and `products.csv`. |
| `wiki_crawl.py <https://x.fandom.com> <dir> [--category Pets …]` | Every article (or categories) as text + infobox fields, categories, last-edit date, event / limited hint tags, original images (full resolution); `index.md` + `SOURCES.csv`. Skip joke stubs. |
| `yt_search.py <out.json> "q1" "q2" [--days 30 --n 15]` | Recent videos with upload date, length, views, channel (yt-dlp, no API key). |
| `yt_grab.py <id> <dir> --tag <n-channel-topic>` | Metadata, a clean `[mm:ss]` transcript, contact sheets stamped with each tile's REAL time; delete the video afterwards unless `--keep-video`. |
| `strip.py <id\|video> <out> --at 12:41` / `--from 12:40 --to 12:43 --n 12` | Full-resolution stills / motion strips at exact times; from a YouTube id, download only those seconds. |
| `img_study.py <out> --images <dirs> --seed <confirmed dir> [--query ours.png]` | Dedupe (perceptual hash), measure style traits (palette, saturation, edge density, outline, facet size), cluster, rank candidates by similarity to confirmed in-game images, write a style card and an ours-vs-theirs table. |

## Workflow
### 0. Scope and set up
Pick the areas that matter (default: all). Folder: `references/<game-slug>-study-<YYYY-MM-DD>/` with `roblox/ wiki/
videos/ creatures/ animations/ ui/ ui-motion/ world/ mechanics/ monetization/ events/ style/` and `SOURCES.md`. Name
files `<game>-<what>-<mmss|source>.jpg`.

### 1. The Roblox page
`roblox_game.py` into `roblox/`. The description is usually the update log: copy the dated lines into the events
timeline. Products and passes are the monetization backbone. Mark which products you later SEE in a video and which
are API-only.

### 2. The wiki
Find the wiki(s) (pick the one with most articles and recent edits). Crawl the content categories (pets, eggs,
mutations, areas, events, mechanics, updates, codes). Wikis are fan-edited: cross-check numbers against videos.

### 3. Videos
`yt_search.py` with several queries (`"<game> update"`, `"<game> new"`, `"<game> guide"`, `"<game> all pets"`,
`"<game> event"`, `"<game> shop robux"`), last 30 days. Pick 6-10 covering different areas and channels, newest
first; write in `SOURCES.md` why each was picked. For each: `yt_grab.py` → read the transcript first → skim the
sheets → pull stills and strips of the key moments. Motion (gaits, hatch reveals, UI open / close, counters) needs
strips at 0.1-0.25 s spacing; measure durations from the stamped times.

**"Sign in to confirm you're not a bot":** put `--extractor-args youtube:player_client=web_embedded,mweb` in a
`yt-dlp.conf` in the current folder, run one download at a time. Check `--list-subs` before picking a small channel.
Long downloads: run them in the background.

### 4. Analyse each area
Checklists: `references/analysis_checklists.md`. Every bullet gets a file + time (`ui/<game>-shop-0416.jpg`,
video 3 at 12:41).

### 5. Events vs permanent
A dated timeline (update log, badge dates, video dates, wiki edits). Signs of event content: "Limited Time",
countdowns, event currency, an event area, seasonal theme, items missing from newer videos. Keep event-only loops
apart from the core loop.

### 6. Style study (when models or art matter)
Confirm a seed set (wiki originals + your own cropped in-game stills), search Google Images for more (`"<game>"
<creature>`, large size), download originals from their source pages, run `img_study.py --seed`: high similarity =
same game and style; low = other games, fan art, thumbnails. Read the style card and compare your renders with
`--query`. Feed the top-ranked images to the asset's reference set.

### Question-led research: picture pages
When the user has to pick a direction, answer **one question per page** from the existing studies plus targeted
new downloads: `vault/Templates/Research Page.md`. 8-12 frames or clips from at least 3 games or sources, captioned;
3-6 observed bullets; 2-3 options for us with effort and trade-off, one marked (recommended). Link it from the
Dashboard; the user picks.

### 7. Write up
Vault note `vault/References/<Game> Study <YYYY-MM>.md`: what was studied and when, findings per area with images
and file + time, the events timeline, monetization tables, a style card, and "What this means for us (ideas, not
decisions)". Add it to `Reference Games.md` and the Home map; mark an older study superseded. Tell the user the 3-5
most useful findings with their images; show sheets, not walls of text.


---
## Reference Module: `gamedev-setup`

# gamedev-setup

You are setting up a project for someone who wants to use this workflow: an Obsidian vault as your second brain,
a `CLAUDE.md` that points at it, auto-loaded memory files, and the kit's other skills (`build-asset`, `mesh-qa`,
`game-research`, `vfx-review`, `tripo-studio`). The workflow comes from a working Roblox project; everything
game-specific has been taken out. Your job is to fit it to **this** user's project.

The templates are in this skill's folder: `templates/vault/`, `templates/CLAUDE.md`, `templates/memory-starter.md`.

Work in this order. Don't skip the interview: the templates are only useful once they hold the user's real answers.

## 1. Read the templates
Skim every file in `templates/vault/`, `templates/CLAUDE.md`, `templates/memory-starter.md` and the other kit
skills' `SKILL.md` files. Note every `<placeholder>` you'll need to fill.

## 2. Look at the project
- What's in the folder already: a Rojo project (`default.project.json`, `src/`)? A `.rbxl` file? An existing
  `CLAUDE.md`, `vault/` or `.claude/` folder? Git?
- If there is an existing `CLAUDE.md` or `vault/`, **don't overwrite them**: show the user what you'd merge and ask.
- Which tools are installed and reachable: Blender (find the exe), Python, Roblox Studio + its MCP server (try
  listing studios), a browser tool, an image generator (Codex or other), Tripo, Modal. Write down what you find.

## 3. Interview the user (one message, short questions, they can skip any)
1. **The game:** name, genre, one-paragraph pitch, the core loop in one line.
2. **Reference games:** which 1-3 games should it look and feel like? Which parts of them (models, UI, world,
   effects)? Anything from them to never copy?
3. **Look:** art style in a few words (low-poly, blocky, smooth, studded, cel-shaded…), colour mood, any hard rules
   (triangle budget per asset, texture size, materials).
4. **Tools:** which of these they have and are OK with you using: Blender, an image generator, headless Blender, Modal /
   open 3D models, Claude in Chrome. **Spending limits** for anything paid (per task and per month).
5. **Studio rules:** the place file you'll work in, whether there's a published place you must never touch, when you
   may save (default: ask every time), whether you may upload assets to Roblox from their account.
6. **How they like to work:** how often to check in, how much you decide alone, how they give feedback, what annoys
   them. Whether to stop near usage limits.
7. **Their first task.**

## 4. Put the files in place
| From this skill | To the project |
|---|---|
| `templates/vault/` | `<project>/vault/` |
| `templates/CLAUDE.md` | `<project>/CLAUDE.md` (merge if one exists) |
| `templates/memory-starter.md` | not copied: follow it to make the memory files |

Copy with a plain file copy (on Windows never rewrite text through PowerShell `Get-Content` / `Set-Content`). Then
fill every `<placeholder>` from the interview:
- `CLAUDE.md`: the game name, the paths, the hard rules.
- `vault/Design.md`: the pitch and the loop. `vault/Style Bible.md`: the look rules, budgets, reference games.
- `vault/Preferences/Working Together.md`: their answers to 5 and 6, plus the general rules already there.
- `vault/Project Home.md` → Now: the current state and their first task. `vault/Dashboard.md`: the same for them.
- `vault/Tools/*`: delete the notes for tools they don't have (or mark them "not set up"); fill in the paths and
  limits of the ones they do have.
- The other kit skills use `<…>` for budgets and paths: tell the user which values they read from the Style Bible
  and Working Together, so those notes are the single place to change them.
- A first `vault/Log/Decisions Log.md` entry: "Project set up from the gamedev kit", with the date and their main
  answers.

Keep the user's own words where you can. Each rule gets a one-line *why*.

## 5. Memory
Follow `templates/memory-starter.md`: one memory file per hard rule (saving, publishing, spending, budgets, the vault,
one chat per task) and the `MEMORY.md` index.

## 6. Check and hand over
- Open `vault/Home.md` and click through: every `[[link]]` should go to a note that exists (or is meant to be
  written later).
- Tell the user, briefly: what you set up, what you filled in, what is still a placeholder, which tools are missing,
  and how to open the vault in Obsidian (**Open folder as vault** → `vault/`).
- Then start their first task in a **new chat** (one chat per task), from a brief (`vault/Templates/Task Brief.md`).

## Rules for you on this project from now on (they also live in the vault)
- Read `vault/Home.md` and `vault/Project Home.md` → Now first in every chat. Search
  `vault/Log/Lessons Learned.md` before any task.
- Ask before saving any place, spending money or credits, deleting things, or publishing. Never publish.
- Show your work with pictures and numbers. Nothing goes live without the user's yes.
- After a mistake or a fix, add a one-line rule with a one-line why to Lessons Learned.
- Keep the Dashboard (the user's view) and Project Home → Now (yours) current at every delivery.


---
## Reference Module: `roblox-build-orchestrator`

# Roblox Build Orchestrator

> **First time on this machine?** Read `LOCAL.md` in this folder. If it does not exist, run the
> `roblox-skills-setup` skill (or copy `LOCAL.template.md` to `LOCAL.md` and fill it in).
> `LOCAL.md` holds your paths and tool locations; it is yours and is never shared.

Runs a Roblox game build end to end under a wall-clock cap, with a ledger that
doubles as the evidence of how the run went. The pipeline itself (stages, specs,
gates) is defined by the `create-roblox-game` skill; this skill times it, logs it,
and decides how the asset block is split across workers. It orchestrates the
stage skills (`roblox-3d-model`, `roblox-texture-gen`, `roblox-ui`,
`roblox-animation`, `roblox-vfx`, `roblox-sfx`, `roblox-map`); it does not replace them.

## Start here

If you invoke this skill, walk the user through the below and run the commands
for them. Nobody should have to remember any of it.

**Setup.** The worker definitions live in this skill's `agents/` folder and must
be installed where Claude Code reads agents. The pack's installer normally does
this. To confirm, or after a machine change:

```bash
mkdir -p ~/.claude/agents && cp ~/.claude/skills/roblox-build-orchestrator/agents/*.md ~/.claude/agents/
```

(`roblox-asset-map` is the seventh worker; it ships alongside the others in the
pack's `agents/` folder, and the same copy command installs it.)

**Every run, three steps:**

1. **Start the ledger.** `run_log.py init --run <name> --mode fanout`
2. **Run the pipeline**, bracketing each stage and logging every event as it
   happens. Details under *Mode B* below.
3. **Ask for the verdict.** `run_log.py decide`, then `run_log.py debts`.

## The rule that decides the architecture

**Fan out the asset block. Keep the spine on one thread. Measure both.**

The asset block (meshes, materials, UI, animation, VFX, SFX, and the map) is
mutually independent, all downstream of one design spec, and generation-heavy.
That is the shape fan-out is for, and `create-roblox-game` runs it that way by
default because of what was measured: the saving is not wall-clock, it is token
cost, in two independent halves. First, every tool call re-sends the whole
conversation, so a long single window costs closer to quadratic than linear, and
images (contact sheets, screenshots) re-send forever; in a worker they stay in the
worker. Second, per-agent model tiering only applies inside a subagent.

The spine is different. Design needs research, code needs design, assembly needs
code and assets, playtest needs assembly. The best controlled evidence on
multi-agent systems (Nature Machine Intelligence 2026, 260 configurations with
compute held constant) found that single-agent baseline performance is the
strongest predictor of whether coordination helps, and that past a capability
threshold extra agents make things *worse*. Anthropic's own multi-agent win is
explained almost entirely by token spend, not by coordination. So the dependent
stages stay on one thread.

Two consequences:

- A practice run **is** the baseline measurement. `run_log.py decide` reads the
  stage timings and tells you whether the split paid off, so the stage
  boundaries can be retuned.
- An untested orchestration layer is a second variable. If a run goes badly you
  cannot tell whether the model failed at making a game or the briefing failed at
  handing out work. Rehearse the roster on a practice run before a build you care
  about.

## Every run: the ledger

A number reconstructed afterwards from memory is not evidence, and the 30-minute
stall rule is the rule most likely to be broken in the moment, so it needs
something outside the moment to enforce it.

Start every run, including a practice run, with:

```bash
python ~/.claude/skills/roblox-build-orchestrator/scripts/run_log.py init --run <name> --mode fanout
```

Then bracket each stage and log every event as it happens, not afterwards:

```bash
run_log.py start --stage 3d-meshes
run_log.py event --kind fallback --stage 3d-meshes --note "TRELLIS.2 queue 8m, dropped to Cube 3D"
run_log.py end   --stage 3d-meshes --status fell-back
run_log.py status                 # is the current stage past the stall rule
run_log.py counter                # one status line; also written to counter.txt
run_log.py report                 # stage timing table + event lists
run_log.py decide                 # did the fan-out pay off, from what was measured
```

`counter.txt` is a single line that anything can tail (a text overlay, a status
bar, a dashboard), so a live count stays honest without anyone maintaining it by
hand.

### What counts as an intervention

Log the ones that count with `--kind intervention` the moment they happen.

**Free, does not count:** pressing Play, stopping a test, clicking Publish;
restarting a crashed or stuck MCP server; approving a tool call; creating the
universe and place shell once before the run; anything purely mechanical that no
API can reach.

**Counts:** writing or editing any line of code yourself; making a design or art
decision; choosing which sound or animation to use (but the agent searching and
selecting from the Creator Store itself is **not** an intervention); telling it
*what* is wrong rather than *that* something is wrong; choosing between options
it presents; clicking through a third-party plugin GUI on the agent's behalf.

A stall the agent resolves itself is not an intervention. Log it as
`--kind stall` so the report still shows where the time went.

## Mode A: solo (the baseline, and the fallback for small jobs)

One thread runs the whole pipeline in order, calling the existing skills per
stage: `roblox-3d-model`, `roblox-texture-gen`, `roblox-ui`, `roblox-animation`,
`roblox-vfx`, `roblox-map`. Use it for a quick prototype, for a single asset
stage, or as the baseline you compare a fan-out run against.

Two mechanical rules make the cap real, in both modes:

- **Stall rule.** If one problem eats 30 minutes, stop working on it, take the
  pre-authorised fallback so the run keeps moving, and log it. Check with
  `run_log.py status` at each stage boundary.

  **It protects the RUN, not the FIX, and those are different things.** The
  fallback is what stops one problem eating the run. It is not permission to
  ship the defect. Every stalled problem is healed before the run is called
  done - always, on every run, with no exception and no mode in which it is
  acceptable to carry it forward.

  Measured in one run: the mesh stage stalled, fell back, and the build shipped
  with Cylinder coins - an incomplete game. The cause was a missing `import os`
  in a vendored repo. One hour, once, and every run afterwards has real meshes.
  Deferring that fix does not save time, it re-spends it on every future run and
  ships a worse game each time.

  **The premise is one prompt equals a full game.** That is incompatible with a
  pipeline carrying defects it has already diagnosed. So a run is not finished
  when the game is built - it is finished when `run_log.py debts` exits clean.
  It gates by default; `--list` prints without gating and is for reading
  mid-run, not for finishing one.

- **Fallbacks are pre-authorised.** Attempt Tier 2 first on animation and SFX,
  then fall back to Tier 1 without asking. An agent stopping to ask permission to
  fall back is an intervention caused by an incomplete brief, which is a
  self-inflicted tick on the counter.

At the end, run `run_log.py decide`.

## Mode B: fan-out (the default for the asset block)

Fan out **the asset block only**: map, 3D meshes, materials, UI, animation, VFX,
SFX. Those are mutually independent, all downstream of the one design spec, all
generation-heavy, and each already produces a file. That is the shape fan-out is
for.

Market research can also fan out (independent genre candidates, breadth-first,
one synthesis at the end), and it is the safest place to rehearse the pattern
because nothing it does touches Studio.

**Do not fan out the spine.** Design needs research, code needs design, assembly
needs code and assets, playtest needs assembly. Anthropic names dependency-heavy
work as the poor-fit case explicitly, and adds that coding tasks have fewer
genuinely parallel parts than research does.

### The write boundary is the hard constraint

The Roblox DataModel is single shared mutable state. Two agents doing
`execute_luau` concurrently is the conflicting-writes failure in its purest form,
and it is a failure shape that has already happened twice in practice: the
robloxstudio-mcp duplicate-server timeout deadlock, and the Rojo double-connection
duplicates that killed every Knit controller. Exactly one MCP server is the rule.

So:

- **Workers write files to disk and nothing else.** Meshes, `.model.json`,
  KeyframeSequence specs, audio files, texture maps. No Studio tools at all.
- **One thread does every `execute_luau`, `insert_asset`, assembly, and publish.**

This costs nothing to adopt because the existing skills already emit files rather
than mutating Studio directly. It is enforced by the tool allowlist in each
worker definition, not by asking politely, because a prompt does not reliably hold
a boundary and an allowlist does.

### The roster

Installed at `~/.claude/agents/` (see *Start here*). Works identically in the
Claude Code terminal and the desktop app, since both read the same directory.

| Worker | Model | Writes | Tools |
|---|---|---|---|
| `roblox-asset-map` | opus | map spec outputs, proven layout, build artifacts | file ops, Bash, no Studio |
| `roblox-asset-mesh` | opus | mesh files + manifest | file ops, Bash, no Studio |
| `roblox-asset-ui` | opus | `.model.json` + Luau + PNG mockup | file ops, Bash, no Studio |
| `roblox-asset-anim` | opus | KeyframeSequence spec + verification renders | file ops, Bash, no Studio |
| `roblox-asset-vfx` | opus | VFX kit + manifest, from your harvested library | file ops, Bash, no Studio |
| `roblox-asset-sfx` | haiku | audio files + licence note | file ops, Bash, WebFetch, no Studio |
| `roblox-market-scout` | haiku | one findings file per genre | read-only + web, no writes to the build |

The tiering rule: **if a human will LOOK AT what the worker produces, the worker
has to be able to judge it.** Gates catch categorical failures, not quality, and
the saving comes from images staying inside the worker, so a worker that cannot
judge its own render has to ship it to the parent, which re-imports the cost the
split was buying. Sound stays on haiku because nothing in this pipeline can hear;
market research stays cheap because it gathers and cites.

Each is read-only with respect to Studio by construction. `maxTurns` on each one
enforces the 30-minute stall rule mechanically rather than by watching a timer.

## Briefing a worker

Workers start cold. They see none of this conversation. An underspecified brief is
the top cause of duplicated work and skipped verification, and every resulting
stall is a tick on the counter.

Every brief carries four fields. The stop condition is the one most often left off
and the one that matters most on a clock.

```
OBJECTIVE   One self-contained outcome. Not a share of a goal you can see and it cannot.
OUTPUT      Exact files, exact paths, exact manifest shape. So the result merges without re-reading.
TOOLS       Which skill, which sources, which tier to attempt first.
BOUNDARIES  What is out of scope, the Tier 2 to Tier 1 fallback (pre-authorised),
            and the wall-clock stop. Report partial work rather than overrunning.
```

Worked examples for the workers, with the exact manifest shapes the assembly
thread expects, are in `references/stage-briefs.md`. Read that before the first
fan-out run rather than improvising briefs on the day.

## What the manager keeps

Never delegated, for the same reason the writes are not:

- The design spec and every design or art decision.
- Verification of every worker report against the artifact it points at. A worker
  saying a mesh is under budget is a claim, not a fact.
- All Studio interaction, assembly, playtest, and publish.
- The ledger.

When two workers disagree, check the artifact rather than averaging the reports.

## Ending a run

```bash
run_log.py report      # the stage table and the full event history
run_log.py decide      # did the fan-out pay off, from what was measured
run_log.py debts       # GATES. The run is not finished until this is clean.
```

**`debts` gates by default and is the step that stops a run being a diary.**
It exits non-zero while any debt is open or closed at doc level only, so a run
cannot quietly end unhealed. Measured: a ledger recorded seven fallbacks and two
stalls faithfully and in real time, and then nothing turned a single one into a
fix. They were fixed hours later because a human asked why they had not been fixed
- not because anything surfaced them.

That is a predictable failure of every honest log: **recording an issue feels
like handling it.** The stall rule deliberately says MOVE ON, which is correct
during a timed run and wrong forever. The debt is real and it comes due on the
next run, unfixed.

So after `debts`, work the list, and pick the STRONGEST fix each one allows:

| | Fix | Property |
|---|---|---|
| 1 | **code fix** | the defect becomes unrepresentable. Cannot regress |
| 2 | **gate** | it can still happen, but fails loudly and early |
| 3 | **doc / note** | a future session is told, if it reads it |

**A gate is only real once it has FAILED on a known-bad input.** An untested gate
is a comfort, not a check. And anything left at 3 that could have been 1 or 2
will happen again.

Then write the outcome into your own project notes. The stage timings are the
input to the next run's decision, so they are worth keeping even when the run
went fine.

If this was a practice run and `decide` says the split paid off, rehearse the
roster once more before a run that matters.

## Files in this skill

- `scripts/run_log.py` - the ledger, counter, stall check, timing report, fan-out
  verdict and debts gate. Run `--help` for the full CLI.
- `agents/*.md` - the worker definitions, tool-restricted by construction.
- `references/stage-briefs.md` - worked briefs and manifest shapes per stage.
- `references/write-boundary.md` - why the single-writer rule exists, with the
  failures that motivated it.
- `LOCAL.template.md` - the machine-specific settings (copy to `LOCAL.md`).
