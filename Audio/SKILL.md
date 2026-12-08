---
name: roblox-audio-sfx-design
description: >-
  Complete production-grade Sound Design, procedural/layered combat SFX, 1.5s
  hold-charge audio choreography, creature vocalizations, UI cues, Roblox
  spatial mixing, voice-stealing, and Earshot QA verification suite.
---

# Master Sound Design, Earshot QA & Roblox Audio Suite (`roblox-audio-sfx-design`)

A complete, standalone, zero-paid-SaaS engineering skill package covering **procedural/layered SFX synthesis**, **mastering & loudness QA**, **1.5s hold-to-charge audio synchronization**, and **120-FPS Roblox spatial audio mixing**.

---

## Progressive-Disclosure Index (Load Only What You Need)

| Task / Need | Load This Reference / Script |
| :--- | :--- |
| **Consolidated Audio Engineering, Foley & Spatial Mixing Manual** | [`references/CONSOLIDATED_CRAFT_MANUAL.md`](references/CONSOLIDATED_CRAFT_MANUAL.md) |
| **Procedural Sound Effects Synthesis & Layering Guides** | [`references/sound-effects/`](references/sound-effects/) + [`scripts/sound-effects/`](scripts/sound-effects/) |
| **Real-World Foley & Acoustic Reference Library** | [`references/real-sound/`](references/real-sound/) + [`scripts/real-sound/`](scripts/real-sound/) |
| **Roblox SFX Verification, Loudness & Upload Helpers** | [`scripts/roblox-sfx/`](scripts/roblox-sfx/) |
| **VFX & Audio Synchronized Environment AgentKit** | [`../VFX/SKILL.md`](../VFX/SKILL.md) |

---

## 1. Core Roblox Audio Architecture & Combat Choreography

1. **Zero Silent / Broken Asset IDs (Prove Every Sound in Studio):**
   - Creator Store / Toolbox metadata `duration` fields are frequently wrong or unpermitted. Every external `rbxassetid://` MUST be verified in Studio (`Sound.IsLoaded == true` and measured `Sound.TimeLength > 0.05`) before shipping in an audio manifest.
   - Always fail inert (`pcall` + fallback or silent skip) so a missing/unpermitted asset never throws during combat.
2. **Complete `1.5s` Hold-Charge & Release Audio Choreography (Zero Overlap):**
   - **`StepChargeHold` (`0.0s -> 1.5s`):** Single monophonic pooled loop/hum per entity (`PlaybackSpeed` rising smoothly `0.85 -> 1.48` with `chargeRatio`, plus a crisp one-shot lock-on chime at `>= 0.96`).
   - **Immediate Clean Cut on Release/Cancel:** The instant `chargeRatio` drops to `0` or fires, fade/stop the hold loop within `<= 0.04s` BEFORE triggering ranged-fire or charged-breaker SFX so charge and release sounds **never stack or clip**.
3. **Species-Authentic 3-Layer Combat Sound Design:**
   - Every melee/ranged/skill cue combines 3 clean frequency layers without mud:
     1. **Transient (`0–35 ms`, `2–8 kHz`):** Beak snap, chitin crack, trident ring, or hydro-cavitation pop.
     2. **Body (`35–220 ms`, `180 Hz–1.8 kHz`):** Heavy displacement, muscular whoosh, cannon thump, or shell slam.
     3. **Sub/Tail (`150–650 ms`, `45–160 Hz` + filtered tail):** Sub-bass impact weight scaled by size/evolution stage (`Base` snappy -> `Evo2` colossal pitch `-8%..-14%`) with a clean fade-out (`0` DC offset, `0` end-clicks).
4. **Suspense / Gacha / Egg Hatching Escalation Audio:**
   - Sync tick/wobble pitch upward on every rarity shake (`Common` 3 shakes -> `Secret` 10+ shakes), building tension into the radiant burst fanfare.

---

## 2. Spatial Mixing, Voice-Stealing & 120-FPS Performance Rules

1. **Voice Cap & Per-Category Cooldowns (`120 FPS` Audio Budget):**
   - Cap simultaneous 3D combat sounds (`<= 12` active emitter voices; prioritize `LocalPlayer` > Boss > nearby PvP > Squad/NPCs). Distant wild NPC battles (`> 180` studs) skip SFX playback completely.
   - Apply subtle random pitch/volume micro-variation (`PlaybackSpeed ±4%`, `Volume ±5%`) on repeated combo swings and interactions to eliminate machine-gun ear fatigue.
2. **Spatial Rolloff & `SoundGroup` Routing:**
   - Route all sounds through user-controllable volume buses (`Master`, `Combat`, `Movement`, `UI`, `Music`).
   - Use `RollOffMode = Enum.RollOffMode.InverseTapered` with realistic spatial distances (`RollOffMinDistance = 14–22`, `RollOffMaxDistance = 140–220`; Boss skills `<= 320`).
   - When using the modern Roblox Audio API (`AudioPlayer` -> `Wire` -> `AudioEmitter` / `AudioDeviceOutput`), clean up wires and players on `Destroying` so orphaned audio graphs never leak memory.
3. **Measured Loudness & Earshot QA Gate:**
   - Check peak headroom (`true peak <= -1.0 dBFS`, zero digital clipping), zero start/end zero-crossing clicks, and clear foreground separation:
     - UI & `LocalPlayer` hits: `-14..-12 LUFS`
     - NPC foley: `-22..-18 LUFS`
     - Ambience bed: `-28..-24 LUFS`
