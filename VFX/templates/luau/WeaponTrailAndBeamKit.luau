--!strict
--[[
    WeaponTrailAndBeamKit.luau
    --------------------------
    120-FPS Reusable VFX Primitives enforcing daylight contrast & zero-leak cleanup:
      - AttachWeaponTrail: Daylight-safe weapon/limb ribbon with smooth teardown
      - SpawnShockwaveRing: VelocityPerpendicular 3D shockwave (NEVER a flat camera sticker!)
      - SpawnHelicalChargeBeams: Dual counter-rotating helical Beam strands with cleanup handle
      - SpawnFlashLight: Shadow-free Quad-Out decaying PointLight burst
]]

local TweenService = game:GetService("TweenService")

local Kit = {}

export type CleanupFn = () -> ()

local function makeAnchoredCarrier(cf: CFrame, name: string, parent: Instance): Part
	local p = Instance.new("Part")
	p.Name = name
	p.Size = Vector3.new(0.2, 0.2, 0.2)
	p.CFrame = cf
	p.Anchored = true
	p.CanCollide = false
	p.CanTouch = false
	p.CanQuery = false
	p.Massless = true
	p.Transparency = 1
	p.Parent = parent
	return p
end

--[[
    Attach a daylight-calibrated Trail onto a weapon Part or live `SkinAnchor_<Joint>`.
    Returns an idempotent `stop()` function — call on swing end, stun, or `track.Stopped`!
]]
function Kit.AttachWeaponTrail(
	anchorPart: BasePart,
	tipOffset: Vector3,
	primaryColor: Color3,
	edgeColor: Color3,
	activeDurationSec: number,
	trailLifetimeSec: number?
): CleanupFn
	local life = trailLifetimeSec or 0.22
	local a0 = Instance.new("Attachment")
	a0.Name = "_VfxTrailRoot"
	a0.Position = Vector3.zero
	a0.Parent = anchorPart

	local a1 = Instance.new("Attachment")
	a1.Name = "_VfxTrailTip"
	a1.Position = tipOffset
	a1.Parent = anchorPart

	local trail = Instance.new("Trail")
	trail.Name = "_VfxWeaponTrail"
	trail.Attachment0 = a0
	trail.Attachment1 = a1
	trail.FaceCamera = true
	trail.Brightness = 1.32 -- Daylight-clamped (<= 1.38)
	trail.LightEmission = 0.40 -- Daylight-clamped (<= 0.42)
	trail.Lifetime = life
	trail.MinLength = 0.07
	trail.WidthScale = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1.0),
		NumberSequenceKeypoint.new(0.65, 0.55),
		NumberSequenceKeypoint.new(1, 0.0),
	})
	trail.Color = ColorSequence.new({
		ColorSequenceKeypoint.new(0, edgeColor),
		ColorSequenceKeypoint.new(0.45, primaryColor),
		ColorSequenceKeypoint.new(1, primaryColor),
	})
	trail.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.24),
		NumberSequenceKeypoint.new(0.65, 0.58),
		NumberSequenceKeypoint.new(1, 1.0),
	})
	trail.Parent = anchorPart

	local stopped = false
	local function stop()
		if stopped then
			return
		end
		stopped = true
		if trail.Parent then
			trail.Enabled = false
		end
		task.delay(life + 0.08, function()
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

	task.delay(activeDurationSec, stop)
	return stop
end

--[[
    Spawn a 3D-oriented shockwave ring (`ParticleOrientation.VelocityPerpendicular`).
    Orient `cf.LookVector` along the ring's normal axis (e.g. strike forward or ground Up).
]]
function Kit.SpawnShockwaveRing(
	parent: Instance,
	cf: CFrame,
	color: Color3,
	ringTexture: string,
	endRadius: number,
	lifetimeSec: number?
)
	local life = lifetimeSec or 0.34
	local carrier = makeAnchoredCarrier(cf, "_VfxShockRing", parent)

	local pe = Instance.new("ParticleEmitter")
	pe.Texture = ringTexture
	pe.Orientation = Enum.ParticleOrientation.VelocityPerpendicular
	pe.EmissionDirection = Enum.NormalId.Front
	pe.Speed = NumberRange.new(0.05, 0.06) -- Tiny non-zero speed locks VelocityPerpendicular axis!
	pe.Lifetime = NumberRange.new(life, life)
	pe.Rate = 0
	pe.Brightness = 1.30
	pe.LightEmission = 0.38
	pe.Color = ColorSequence.new(color)
	pe.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, math.max(0.3, endRadius * 0.16)),
		NumberSequenceKeypoint.new(0.45, endRadius * 0.78),
		NumberSequenceKeypoint.new(1, endRadius),
	})
	pe.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.26),
		NumberSequenceKeypoint.new(0.55, 0.52),
		NumberSequenceKeypoint.new(1, 1.0),
	})
	pe.Parent = carrier
	pe:Emit(1)

	task.delay(life + 0.12, function()
		if carrier.Parent then
			carrier:Destroy()
		end
	end)
end

--[[
    Create dual counter-rotating helical Beams converging toward an anchor part.
    Remember: Beam UV maps texture WIDTH across the ribbon and HEIGHT along travel!
]]
function Kit.CreateHelicalBeams(
	hostPart: BasePart,
	beamTexture: string,
	colorA: Color3,
	colorB: Color3,
	radius: number
): (CleanupFn, (ratio: number, elapsedSec: number) -> ())
	local created: { Instance } = {}
	local strands: { { A0: Attachment, A1: Attachment, Beam: Beam, Sign: number } } = {}

	for _, sign in ipairs({ -1, 1 }) do
		local a0 = Instance.new("Attachment")
		a0.Parent = hostPart
		local a1 = Instance.new("Attachment")
		a1.Position = Vector3.zero
		a1.Parent = hostPart

		local b = Instance.new("Beam")
		b.Attachment0 = a0
		b.Attachment1 = a1
		b.Texture = beamTexture
		b.TextureMode = Enum.TextureMode.Wrap
		b.TextureLength = 2.4
		b.TextureSpeed = 2.8 * sign
		b.Segments = 20
		b.FaceCamera = true
		b.Brightness = 1.32
		b.LightEmission = 0.42
		b.Width0 = 0.25
		b.Width1 = 0.08
		b.CurveSize0 = radius * 0.85 * sign
		b.CurveSize1 = -radius * 0.45 * sign
		b.Color = ColorSequence.new(colorA, colorB)
		b.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1.0),
			NumberSequenceKeypoint.new(0.25, 0.28),
			NumberSequenceKeypoint.new(0.85, 0.24),
			NumberSequenceKeypoint.new(1, 0.85),
		})
		b.Parent = hostPart

		table.insert(created, a0)
		table.insert(created, a1)
		table.insert(created, b)
		table.insert(strands, { A0 = a0, A1 = a1, Beam = b, Sign = sign })
	end

	local function update(ratio: number, elapsedSec: number)
		local r = math.clamp(ratio, 0, 1)
		local curRad = radius * (1.25 - 0.65 * r)
		local spin = elapsedSec * (4.5 + 7.5 * r)
		for idx, s in ipairs(strands) do
			local ang = spin * s.Sign + idx * math.pi
			s.A0.Position = Vector3.new(math.cos(ang) * curRad, math.sin(ang) * curRad, -curRad * 0.9)
			s.Beam.Width0 = 0.14 + 0.34 * r
			s.Beam.Width1 = 0.06 + 0.16 * r
		end
	end

	local function cleanup()
		for _, inst in ipairs(created) do
			if inst.Parent then
				inst:Destroy()
			end
		end
		table.clear(created)
		table.clear(strands)
	end

	return cleanup, update
end

--[[
    Spawn a shadow-free Quad-Out decaying combat PointLight flash (never leaves orphaned lights!).
]]
function Kit.SpawnFlashLight(
	parent: Instance,
	pos: Vector3,
	color: Color3,
	brightness: number,
	range: number,
	durationSec: number?
)
	local dur = durationSec or 0.18
	local carrier = makeAnchoredCarrier(CFrame.new(pos), "_VfxFlashLight", parent)

	local light = Instance.new("PointLight")
	light.Color = color
	light.Brightness = brightness
	light.Range = range
	light.Shadows = false -- Mandatory 120-FPS combat light rule!
	light.Parent = carrier

	local tw = TweenService:Create(
		light,
		TweenInfo.new(dur, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
		{ Brightness = 0 }
	)
	tw:Play()
	task.delay(dur + 0.05, function()
		if carrier.Parent then
			carrier:Destroy()
		end
	end)
end

return Kit
