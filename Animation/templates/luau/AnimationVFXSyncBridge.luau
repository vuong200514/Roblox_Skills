--!strict
--[[
    AnimationVFXSyncBridge.luau
    ---------------------------
    Complete Production Animation <-> VFX Synchronization Bridge (120 FPS safe).

    Implements all 6 Synchronization Pillars:
      1. 4-Tier Bone-Proxy Joint Resolver (`SkinAnchor_*` -> `Bone.TransformedWorldCFrame` -> `BasePart` -> `Root`)
      2. Coordinate Orientation (`CLOUD_YAW_FIX`) & Wide-Wingspan Scale Clamp (`bodyDim`)
      3. 4-Phase Strike Envelope (`ComputeAttackEnvelope`) & Live-Anchor `StartAttackVFX`
      4. Continuous 1.5s 3-Phase Hold-to-Charge State Machine (`StepChargeWindUp`)
      5. Unified Hitstop Clock + Tactile Micro-Shudder (`TriggerHitstop`, `GetHitstopState`) — 0.000° camera roll!
      6. Batched `workspace:BulkMoveTo` Follower Loop for world-space VFX anchors
]]

local RunService = game:GetService("RunService")

local AnimationVFXSyncBridge = {}

-- Blender `-Y` forward VFX meshes rotated `180°` around Y align `1:1` with Roblox `-Z` LookVector.
AnimationVFXSyncBridge.CLOUD_YAW_FIX = CFrame.Angles(0, math.pi, 0)

export type EmitHandleLike = {
	freeze: (self: any, seconds: number) -> (),
	setTimeScale: (self: any, scale: number) -> (),
	stop: (self: any) -> (),
}

export type AttackVFXOptions = {
	RigModel: Model,
	JointParts: { [string]: BasePart }?,
	PrimaryJoint: string,
	WeaponJoints: { string }?,
	ImpactDelaySec: number?,
	DurationSec: number?,
	OnWindUp: ((getLiveCF: () -> CFrame) -> ())?,
	OnImpact: ((getLiveCF: () -> CFrame) -> ())?,
	OnStep: ((alpha: number, wind: number, strike: number, follow: number, liveCF: CFrame) -> ())?,
	OnFinish: ((wasCancelled: boolean) -> ())?,
}

export type AttackSyncHandle = {
	Cancel: (self: AttackSyncHandle) -> (),
	IsActive: (self: AttackSyncHandle) -> boolean,
}

export type ChargeCallbacks = {
	OnPhase1Suction: ((liveCF: CFrame, ratio: number) -> ())?,
	OnPhase2HelixCore: ((liveCF: CFrame, ratio: number) -> ())?,
	OnPhase3ReadyOnce: ((liveCF: CFrame) -> ())?,
	OnCleanup: ((rigModel: Model) -> ())?,
}

type HitstopRecord = {
	UntilTime: number,
	TimeScale: number,
	ShudderAmp: number,
}

type ChargeRecord = {
	FiredReadyFlash: boolean,
	CleanupConn: RBXScriptConnection?,
	OnCleanup: ((rigModel: Model) -> ())?,
}

type FollowerEntry = {
	Part: BasePart,
	GetCF: () -> CFrame?,
	ExpiresAt: number?,
}

local JOINT_ALIASES: { [string]: { string } } = {
	Jaw = { "SkinAnchor_Jaw", "SkinAnchor_Head", "Jaw", "Head" },
	Head = { "SkinAnchor_Head", "Head", "Neck_01" },
	PectoralFinL = { "SkinAnchor_PectoralFinL", "SkinAnchor_FlipperFL", "PectoralFinL", "FlipperFL" },
	PectoralFinR = { "SkinAnchor_PectoralFinR", "SkinAnchor_FlipperFR", "PectoralFinR", "FlipperFR" },
	FlipperFL = { "SkinAnchor_FlipperFL", "SkinAnchor_PectoralFinL", "FlipperFL", "PectoralFinL" },
	FlipperFR = { "SkinAnchor_FlipperFR", "SkinAnchor_PectoralFinR", "FlipperFR", "PectoralFinR" },
	MandibleL = { "SkinAnchor_MandibleL", "SkinAnchor_ClawL", "MandibleL", "ClawL" },
	MandibleR = { "SkinAnchor_MandibleR", "SkinAnchor_ClawR", "MandibleR", "ClawR" },
	CannonL = { "SkinAnchor_CannonL", "SkinAnchor_Turret", "CannonL", "Turret" },
	CannonR = { "SkinAnchor_CannonR", "SkinAnchor_Turret", "CannonR", "Turret" },
	Turret = { "SkinAnchor_Turret", "Turret", "Spine_01" },
	Tail_03 = { "SkinAnchor_Tail_03", "SkinAnchor_Tail_02", "Tail_03", "Tail_02" },
}

local hitstops: { [Model]: HitstopRecord } = setmetatable({}, { __mode = "k" }) :: any
local chargeStates: { [Model]: ChargeRecord } = setmetatable({}, { __mode = "k" }) :: any
local followers: { FollowerEntry } = {}
local followerConn: RBXScriptConnection? = nil

--------------------------------------------------------------------------------
-- 1. Spatial Joint & Scale Resolution
--------------------------------------------------------------------------------

function AnimationVFXSyncBridge.ComputeBodyDimScale(rigModel: Model, fallbackScale: number?): number
	local _, ext = rigModel:GetBoundingBox()
	local maxDim = math.max(ext.X, ext.Y, ext.Z)
	if maxDim <= 1e-3 then
		return fallbackScale or 1.0
	end
	-- Clamps wide-wingspan gliders (Manta/Dragon/Bird) so VFX never spawns 2x oversized!
	local bodyDim = math.min(maxDim, (ext.X + ext.Y + ext.Z) * 0.46)
	return math.clamp(bodyDim / 8.0, 0.25, 12.0)
end

function AnimationVFXSyncBridge.ResolveJointCFrame(
	rigModel: Model?,
	jointParts: { [string]: BasePart }?,
	jointName: string,
	fallbackCF: CFrame?
): CFrame
	local root = if rigModel then rigModel.PrimaryPart else nil
	local baseCF = fallbackCF or (if root then root.CFrame else CFrame.identity)
	if not rigModel or not rigModel.Parent then
		return baseCF
	end
	local lookCF = if root then root.CFrame else baseCF
	local candidates = JOINT_ALIASES[jointName] or { "SkinAnchor_" .. jointName, jointName }

	-- 1. Fast dictionary lookup via pre-bound `jointParts` map
	if jointParts then
		for _, cname in ipairs(candidates) do
			local jp = jointParts[cname]
			if jp and jp.Parent then
				return CFrame.lookAt(jp.Position, jp.Position + lookCF.LookVector, lookCF.UpVector)
			end
		end
	end

	-- 2. Direct rig hierarchy lookup: SkinAnchor Attachment -> Bone.TransformedWorldCFrame -> BasePart
	for _, cname in ipairs(candidates) do
		local inst = rigModel:FindFirstChild(cname, true)
		if inst then
			if inst:IsA("Attachment") then
				local p = inst.WorldPosition
				return CFrame.lookAt(p, p + lookCF.LookVector, lookCF.UpVector)
			elseif inst:IsA("Bone") then
				local p = inst.TransformedWorldCFrame.Position
				return CFrame.lookAt(p, p + lookCF.LookVector, lookCF.UpVector)
			elseif inst:IsA("BasePart") then
				local p = inst.Position
				return CFrame.lookAt(p, p + lookCF.LookVector, lookCF.UpVector)
			end
		end
	end

	return baseCF
end

--------------------------------------------------------------------------------
-- 2. 4-Phase Game-Feel Strike Envelope (Animation & VFX Parity)
--------------------------------------------------------------------------------

function AnimationVFXSyncBridge.ComputeAttackEnvelope(alpha: number): (number, number, number)
	if alpha < -0.001 then
		local c = math.clamp(-alpha, 0, 1)
		return c * c * (3.0 - 2.0 * c), 0.0, 0.0
	end
	local a = math.clamp(alpha, 0, 1)
	if a <= 0.001 then
		return 0.0, 0.0, 0.0
	end

	local wind = 0.0
	if a < 0.24 then
		local u = a / 0.24
		wind = u * u * (3.0 - 2.0 * u)
	elseif a < 0.34 then
		local u = (a - 0.24) / 0.10
		wind = 1.0 - (u * u * (3.0 - 2.0 * u))
	end

	local strike = 0.0
	if a > 0.22 then
		if a < 0.35 then
			local u = (a - 0.22) / 0.13
			strike = u * u * (3.0 - 2.0 * u)
		elseif a < 0.56 then
			local u = (a - 0.35) / 0.21
			strike = 1.0 - 0.08 * (u * u * (3.0 - 2.0 * u))
		else
			local u = (a - 0.56) / 0.44
			strike = 0.92 * 0.5 * (1.0 + math.cos(u * math.pi))
		end
	end

	local follow = if a > 0.36 then 0.5 * (1.0 - math.cos(((a - 0.36) / 0.64) * math.pi * 2.0)) else 0.0

	return wind, strike, follow
end

--------------------------------------------------------------------------------
-- 3. Live Weapon Trail & Attack Sync Lifecycle
--------------------------------------------------------------------------------

function AnimationVFXSyncBridge.AttachWeaponTrail(
	anchorPart: BasePart,
	tipOffset: Vector3,
	primaryColor: Color3,
	edgeColor: Color3,
	activeDurationSec: number,
	trailLifetimeSec: number?
): () -> ()
	local a0 = Instance.new("Attachment")
	a0.Name = "_SyncTrailRoot"
	a0.Position = Vector3.zero
	a0.Parent = anchorPart

	local a1 = Instance.new("Attachment")
	a1.Name = "_SyncTrailTip"
	a1.Position = tipOffset
	a1.Parent = anchorPart

	local trail = Instance.new("Trail")
	trail.Name = "_SyncWeaponTrail"
	trail.Attachment0 = a0
	trail.Attachment1 = a1
	trail.FaceCamera = true
	trail.LightEmission = 0.38 -- Clamped for crisp daylight readability!
	trail.Brightness = 1.32
	trail.Lifetime = trailLifetimeSec or 0.24
	trail.MinLength = 0.08
	trail.Color = ColorSequence.new({
		ColorSequenceKeypoint.new(0, edgeColor),
		ColorSequenceKeypoint.new(0.45, primaryColor),
		ColorSequenceKeypoint.new(1, primaryColor),
	})
	trail.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.24),
		NumberSequenceKeypoint.new(0.65, 0.55),
		NumberSequenceKeypoint.new(1, 1.0),
	})
	trail.Parent = anchorPart

	local cleaned = false
	local function stopAndCleanup()
		if cleaned then
			return
		end
		cleaned = true
		if trail.Parent then
			trail.Enabled = false
		end
		task.delay((trailLifetimeSec or 0.24) + 0.08, function()
			if trail.Parent then
				trail:Destroy()
			end
			if a0.Parent then
				a0:Destroy()
			end
			if a1.Parent then
				a1:Destroy()
			end
		end)
	end

	task.delay(activeDurationSec, stopAndCleanup)
	return stopAndCleanup
end

function AnimationVFXSyncBridge.StartAttackVFX(options: AttackVFXOptions): AttackSyncHandle
	local rigModel = options.RigModel
	local duration = math.max(0.12, options.DurationSec or 0.52)
	local impactDelay = math.clamp(options.ImpactDelaySec or 0.07, 0.0, duration)
	local active = true
	local firedImpact = false
	local elapsed = 0.0
	local conn: RBXScriptConnection? = nil

	local function getLiveCF(): CFrame
		return AnimationVFXSyncBridge.ResolveJointCFrame(
			rigModel,
			options.JointParts,
			options.PrimaryJoint,
			if rigModel.PrimaryPart then rigModel.PrimaryPart.CFrame else CFrame.identity
		)
	end

	local function finish(cancelled: boolean)
		if not active then
			return
		end
		active = false
		if conn then
			conn:Disconnect()
			conn = nil
		end
		if options.OnFinish then
			options.OnFinish(cancelled)
		end
	end

	if options.OnWindUp then
		options.OnWindUp(getLiveCF)
	end

	conn = RunService.RenderStepped:Connect(function(dt)
		if not active or not rigModel.Parent then
			finish(true)
			return
		end
		local timeScale = AnimationVFXSyncBridge.GetTimeScale(rigModel)
		elapsed += dt * timeScale
		local alpha = math.clamp(elapsed / duration, 0, 1)

		if not firedImpact and elapsed >= impactDelay then
			firedImpact = true
			if options.OnImpact then
				options.OnImpact(getLiveCF)
			end
		end

		if options.OnStep then
			local wind, strike, follow = AnimationVFXSyncBridge.ComputeAttackEnvelope(alpha)
			options.OnStep(alpha, wind, strike, follow, getLiveCF())
		end

		if elapsed >= duration then
			finish(false)
		end
	end)

	local handle: AttackSyncHandle = {
		Cancel = function(_self)
			finish(true)
		end,
		IsActive = function(_self)
			return active
		end,
	}
	return handle
end

--------------------------------------------------------------------------------
-- 4. Continuous 1.5s 3-Phase Hold-to-Charge Sync
--------------------------------------------------------------------------------

function AnimationVFXSyncBridge.CleanupCharge(rigModel: Model)
	local rec = chargeStates[rigModel]
	if not rec then
		return
	end
	chargeStates[rigModel] = nil
	if rec.CleanupConn then
		rec.CleanupConn:Disconnect()
	end
	if rec.OnCleanup then
		rec.OnCleanup(rigModel)
	end
end

function AnimationVFXSyncBridge.StepChargeWindUp(
	rigModel: Model,
	jointParts: { [string]: BasePart }?,
	muzzleJoint: string,
	chargeRatio: number,
	callbacks: ChargeCallbacks
)
	if chargeRatio <= 0.01 or not rigModel.Parent then
		AnimationVFXSyncBridge.CleanupCharge(rigModel)
		return
	end

	local rec = chargeStates[rigModel]
	if not rec then
		rec = {
			FiredReadyFlash = false,
			OnCleanup = callbacks.OnCleanup,
			CleanupConn = rigModel.AncestryChanged:Connect(function(_, parent)
				if not parent then
					AnimationVFXSyncBridge.CleanupCharge(rigModel)
				end
			end),
		}
		chargeStates[rigModel] = rec
	end

	local liveCF = AnimationVFXSyncBridge.ResolveJointCFrame(rigModel, jointParts, muzzleJoint)
	if chargeRatio < 0.33 then
		if callbacks.OnPhase1Suction then
			callbacks.OnPhase1Suction(liveCF, chargeRatio / 0.33)
		end
	else
		if callbacks.OnPhase2HelixCore then
			callbacks.OnPhase2HelixCore(liveCF, math.clamp((chargeRatio - 0.33) / 0.67, 0, 1))
		end
		if chargeRatio >= 0.95 and not rec.FiredReadyFlash then
			rec.FiredReadyFlash = true
			if callbacks.OnPhase3ReadyOnce then
				callbacks.OnPhase3ReadyOnce(liveCF)
			end
		end
	end
end

--------------------------------------------------------------------------------
-- 5. Unified Hitstop & Micro-Shudder (Zero Camera Roll!)
--------------------------------------------------------------------------------

function AnimationVFXSyncBridge.TriggerHitstop(
	rigModel: Model,
	vfxHandle: EmitHandleLike?,
	durationSec: number?,
	timeScale: number?,
	shudderAmp: number?
)
	local dur = math.clamp(durationSec or 0.07, 0.02, 0.14)
	local scale = math.clamp(timeScale or 0.14, 0.0, 0.5)
	local now = os.clock()
	hitstops[rigModel] = {
		UntilTime = math.max(now + dur, if hitstops[rigModel] then hitstops[rigModel].UntilTime else 0),
		TimeScale = scale,
		ShudderAmp = shudderAmp or 0.22,
	}
	if vfxHandle then
		if scale <= 0.02 then
			vfxHandle:freeze(dur)
		else
			vfxHandle:setTimeScale(scale)
			task.delay(dur, function()
				vfxHandle:setTimeScale(1.0)
			end)
		end
	end
end

function AnimationVFXSyncBridge.GetTimeScale(rigModel: Model, nowSec: number?): number
	local rec = hitstops[rigModel]
	if not rec then
		return 1.0
	end
	local t = nowSec or os.clock()
	if t < rec.UntilTime then
		return rec.TimeScale
	end
	hitstops[rigModel] = nil
	return 1.0
end

function AnimationVFXSyncBridge.ApplyHitstopShudder(rigModel: Model, baseCF: CFrame, nowSec: number?): CFrame
	local rec = hitstops[rigModel]
	if not rec then
		return baseCF
	end
	local t = nowSec or os.clock()
	if t >= rec.UntilTime then
		hitstops[rigModel] = nil
		return baseCF
	end
	-- Lateral micro-shudder strictly on the rig body (NEVER roll CurrentCamera!)
	return baseCF + baseCF.RightVector * (math.sin(t * 95.0) * rec.ShudderAmp)
end

--------------------------------------------------------------------------------
-- 6. 120-FPS Batched `BulkMoveTo` World Follower Loop
--------------------------------------------------------------------------------

local function ensureFollowerLoop()
	if followerConn then
		return
	end
	followerConn = RunService.RenderStepped:Connect(function()
		local count = #followers
		if count == 0 then
			if followerConn then
				followerConn:Disconnect()
				followerConn = nil
			end
			return
		end
		local now = os.clock()
		local parts: { BasePart } = {}
		local cfs: { CFrame } = {}
		for i = count, 1, -1 do
			local entry = followers[i]
			if not entry.Part.Parent or (entry.ExpiresAt and now >= entry.ExpiresAt) then
				table.remove(followers, i)
			else
				local cf = entry.GetCF()
				if cf then
					table.insert(parts, entry.Part)
					table.insert(cfs, cf)
				else
					table.remove(followers, i)
				end
			end
		end
		if #parts > 0 then
			workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged)
		end
	end)
end

function AnimationVFXSyncBridge.RegisterWorldFollower(part: BasePart, getTargetCF: () -> CFrame?, durationSec: number?)
	table.insert(followers, {
		Part = part,
		GetCF = getTargetCF,
		ExpiresAt = if durationSec then os.clock() + durationSec else nil,
	})
	ensureFollowerLoop()
end

return AnimationVFXSyncBridge
