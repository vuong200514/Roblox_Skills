--!strict
--[[
    AnimatorTrackController.luau
    ----------------------------
    Production wrapper for Standard Roblox `Animator` / `AnimationTrack` rigs (R15 / R6 / AnimationController):
      - Safe track loading & caching on `Animator` (never deprecated Humanoid:LoadAnimation)
      - Explicit Priority & Weight control
      - Frame-exact VFX synchronization via `GetMarkerReachedSignal()` (KeyframeMarkers!)
      - Bulletproof cleanup on BOTH `Stopped` (interruption/stun) and `Ended` (post-fade)
      - Modern R15 `AnimationConstraint` procedural offset helper (`PreSimulation` + `joint.Transform`)
      - Server Authority `BindToSimulation()` safe active-track query helper
]]

local RunService = game:GetService("RunService")

local AnimatorTrackController = {}
AnimatorTrackController.__index = AnimatorTrackController

export type MarkerMap = { [string]: (param: string) -> () }

export type PlayOptions = {
	Priority: Enum.AnimationPriority?,
	FadeTime: number?,
	Weight: number?,
	Speed: number?,
	Looped: boolean?,
	Markers: MarkerMap?,
	OnInterrupt: (() -> ())?,
	OnComplete: (() -> ())?,
}

export type ActiveHandle = {
	Track: AnimationTrack,
	Stop: (self: ActiveHandle, fadeTime: number?) -> (),
	Freeze: (self: ActiveHandle, durationSec: number, slowSpeed: number?) -> (),
}

export type Controller = typeof(setmetatable(
	{} :: {
		Animator: Animator,
		_tracks: { [string]: AnimationTrack },
		_activeConns: { RBXScriptConnection },
	},
	AnimatorTrackController
))

function AnimatorTrackController.new(rigModel: Model): Controller?
	local host = rigModel:FindFirstChildOfClass("Humanoid") or rigModel:FindFirstChildOfClass("AnimationController")
	if not host then
		return nil
	end
	local animator = host:FindFirstChildOfClass("Animator")
	if not animator then
		animator = Instance.new("Animator")
		animator.Parent = host
	end
	return setmetatable({
		Animator = animator,
		_tracks = {},
		_activeConns = {},
	}, AnimatorTrackController)
end

function AnimatorTrackController.Preload(self: Controller, clipMap: { [string]: string })
	for name, assetId in clipMap do
		if not self._tracks[name] then
			local anim = Instance.new("Animation")
			anim.Name = name
			anim.AnimationId = assetId
			local ok, track = pcall(function()
				return self.Animator:LoadAnimation(anim)
			end)
			anim:Destroy()
			if ok and track then
				self._tracks[name] = track
			else
				warn(`AnimatorTrackController: failed to load clip '{name}' ({assetId})`)
			end
		end
	end
end

--[[
    Play a preloaded animation with synchronized `GetMarkerReachedSignal` VFX callbacks.
    NOTE: Signals ONLY trigger for authored `KeyframeMarker`s (NOT renamed `Keyframe.Name`!).
]]
function AnimatorTrackController.Play(self: Controller, clipName: string, options: PlayOptions?): ActiveHandle?
	local track = self._tracks[clipName]
	if not track then
		warn(`AnimatorTrackController: clip '{clipName}' is not preloaded`)
		return nil
	end

	local opts = options or {} :: PlayOptions
	if opts.Priority then
		track.Priority = opts.Priority
	end
	if opts.Looped ~= nil then
		track.Looped = opts.Looped
	end

	local conns: { RBXScriptConnection } = {}
	local cleaned = false

	local function cleanupConnections()
		if cleaned then
			return
		end
		cleaned = true
		for _, c in conns do
			c:Disconnect()
		end
		table.clear(conns)
	end

	if opts.Markers then
		for markerName, callback in opts.Markers do
			table.insert(
				conns,
				track:GetMarkerReachedSignal(markerName):Connect(function(param: string)
					callback(param)
				end)
			)
		end
	end

	-- `Stopped` fires immediately on interruption/cancel: disable trails & cancel charge VFX here!
	table.insert(
		conns,
		track.Stopped:Connect(function()
			if opts.OnInterrupt then
				opts.OnInterrupt()
			end
		end)
	)

	-- `Ended` fires post-fade: disconnect marker listeners & release pooled VFX cleanly!
	table.insert(
		conns,
		track.Ended:Connect(function()
			cleanupConnections()
			if opts.OnComplete then
				opts.OnComplete()
			end
		end)
	)

	track:Play(opts.FadeTime or 0.08, opts.Weight or 1.0, opts.Speed or 1.0)

	local handle: ActiveHandle = {
		Track = track,
		Stop = function(_self, fadeTime: number?)
			if track.IsPlaying then
				track:Stop(fadeTime or 0.08)
			end
			cleanupConnections()
		end,
		Freeze = function(_self, durationSec: number, slowSpeed: number?)
			if not track.IsPlaying then
				return
			end
			local prevSpeed = if track.Speed > 0.01 then track.Speed else 1.0
			track:AdjustSpeed(slowSpeed or 0.06)
			task.delay(durationSec, function()
				if track.IsPlaying then
					track:AdjustSpeed(prevSpeed)
				end
			end)
		end,
	}
	return handle
end

function AnimatorTrackController.Destroy(self: Controller)
	for _, track in self._tracks do
		if track.IsPlaying then
			track:Stop(0)
		end
	end
	table.clear(self._tracks)
end

--[[
    Modern R15 `AnimationConstraint` / `Motor6D` procedural offset hook.
    ALWAYS write to `joint.Transform` in `RunService.PreSimulation`, NEVER read-only `C0`/`C1`!
]]
function AnimatorTrackController.BindProceduralOffset(
	joint: Instance,
	computeOffset: (dt: number) -> CFrame
): RBXScriptConnection
	return RunService.PreSimulation:Connect(function(dt: number)
		if not joint.Parent then
			return
		end
		if joint:IsA("Motor6D") or joint:IsA("AnimationConstraint") then
			(joint :: any).Transform = (joint :: any).Transform * computeOffset(dt)
		end
	end)
end

--[[
    Server Authority safe query: reads live active tracks instead of trusting rollback-stale handles.
]]
function AnimatorTrackController.IsClipPlayingSafe(animator: Animator, clipName: string): boolean
	for _, t in animator:GetPlayingAnimationTracks() do
		if t.Name == clipName and t.IsPlaying then
			return true
		end
	end
	return false
end

return AnimatorTrackController
