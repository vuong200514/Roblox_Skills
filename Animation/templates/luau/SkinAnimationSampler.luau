--!strict
--!native
--[[
    SkinAnimationSampler.luau
    -------------------------
    Production 120-FPS Native Sampler for 30-FPS Smooth-Skinned `ClipsV3` rigs.
    Features:
      - Zero-allocation buffer decoding via EncodingService:Base64Decode
      - Rest-basis conjugation (`axisInv * pose * axis`) for exact Bone.Transform mapping
      - Same-frame `SkinAnchor_*` Motor6D bone-proxy synchronization (zero 1-frame VFX lag!)
      - Smooth locomotion blending (`SwimIdle` <-> `SwimFast`) + `Charge1_5s`, Combo 1-3, `RangedFire`, `SkillCast`
      - Built-in NaN / position-explosion safety guard
]]

local EncodingService = game:GetService("EncodingService")

local SkinAnimationSampler = {}

export type ClipSample = {
	Joints: { string },
	Samples: buffer,
	Count: number,
	Duration: number,
	StrideFloats: number, -- 6 = (px,py,pz, rx,ry,rz) or 7 = (px,py,pz, qx,qy,qz,qw)
	Index: { [string]: number },
}

export type AnchorBinding = {
	Motor: Motor6D,
	Bone: Bone,
	AxisInv: CFrame,
}

export type RigState = {
	Model: Model,
	Root: BasePart,
	Clips: { [string]: ClipSample },
	Bones: { [string]: Bone },
	Basis: { [string]: CFrame },
	BasisInv: { [string]: CFrame },
	LastTransforms: { [string]: CFrame },
	Joints: { string },
	AnchorBindings: { AnchorBinding },
	Cycle: number,
	CachedScale: number,
	ScaleRefreshTick: number,
}

local ATTACK_CLIPS = { "BiteAttack", "AttackCombo2", "AttackCombo3" }
local library: { [ModuleScript]: { [string]: ClipSample } } = setmetatable({}, { __mode = "k" }) :: any
local rigs: { [{ [string]: Motor6D }]: RigState } = setmetatable({}, { __mode = "k" }) :: any

local function ease(t: number): number
	local x = math.clamp(t, 0, 1)
	return x * x * (3 - 2 * x)
end

local function loadClipLibrary(clipModule: ModuleScript): { [string]: ClipSample }
	local cached = library[clipModule]
	if cached then
		return cached
	end
	local decoded: { [string]: ClipSample } = {}
	local raw = require(clipModule) :: { [string]: { any } }
	for name, clip in raw do
		local joints = clip[1] :: { string }
		local index: { [string]: number } = {}
		for i, joint in joints do
			index[joint] = i
		end
		local buf = EncodingService:Base64Decode(buffer.fromstring(clip[2] :: string))
		local count = clip[3] :: number
		local totalFloats = buffer.len(buf) // 4
		local jointCount = math.max(1, #joints)
		local stride = if count > 0 then math.round(totalFloats / (count * jointCount)) else 6
		decoded[name] = {
			Joints = joints,
			Samples = buf,
			Count = count,
			Duration = (clip[4] :: number?) or math.max(0.05, (count - 1) / 30),
			StrideFloats = if stride == 7 then 7 else 6,
			Index = index,
		}
	end
	library[clipModule] = decoded
	return decoded
end

local function readPoseAtFrame(clip: ClipSample, frameIdx: number, jointIdx: number): CFrame
	local stride = clip.StrideFloats
	local jointCount = #clip.Joints
	local byteOffset = ((frameIdx * jointCount + (jointIdx - 1)) * stride) * 4
	local buf = clip.Samples
	if byteOffset < 0 or byteOffset + stride * 4 > buffer.len(buf) then
		return CFrame.identity
	end
	local px = buffer.readf32(buf, byteOffset)
	local py = buffer.readf32(buf, byteOffset + 4)
	local pz = buffer.readf32(buf, byteOffset + 8)
	if stride == 7 then
		local qx = buffer.readf32(buf, byteOffset + 12)
		local qy = buffer.readf32(buf, byteOffset + 16)
		local qz = buffer.readf32(buf, byteOffset + 20)
		local qw = buffer.readf32(buf, byteOffset + 24)
		return CFrame.new(px, py, pz, qx, qy, qz, qw)
	else
		local rx = buffer.readf32(buf, byteOffset + 12)
		local ry = buffer.readf32(buf, byteOffset + 16)
		local rz = buffer.readf32(buf, byteOffset + 20)
		return CFrame.new(px, py, pz) * CFrame.fromEulerAnglesXYZ(rx, ry, rz)
	end
end

local function sampleClip(clip: ClipSample?, joint: string, alpha: number, cyclic: boolean): CFrame
	if not clip or clip.Count <= 0 then
		return CFrame.identity
	end
	local jIdx = clip.Index[joint]
	if not jIdx then
		return CFrame.identity
	end
	if clip.Count == 1 then
		return readPoseAtFrame(clip, 0, jIdx)
	end
	local f = if cyclic then (alpha % 1) * (clip.Count - 1) else math.clamp(alpha, 0, 1) * (clip.Count - 1)
	local i0 = math.floor(f)
	local i1 = math.min(i0 + 1, clip.Count - 1)
	local frac = f - i0
	local cf0 = readPoseAtFrame(clip, i0, jIdx)
	if frac <= 1e-4 or i0 == i1 then
		return cf0
	end
	return cf0:Lerp(readPoseAtFrame(clip, i1, jIdx), frac)
end

--[[
    Bind a smooth-skinned Model to a ClipsV3 ModuleScript.
    Discovers all `Bone` instances and any `Motor6D` tagged with attribute `SkinAnchor = "<BoneName>"`.
]]
function SkinAnimationSampler.Bind(
	model: Model,
	clipModule: ModuleScript,
	motors: { [string]: Motor6D },
	jointParts: { [string]: BasePart }?
): boolean
	local root = model.PrimaryPart
	if not root then
		return false
	end
	local data = loadClipLibrary(clipModule)
	local bones: { [string]: Bone } = {}
	local basis: { [string]: CFrame } = {}
	local basisInv: { [string]: CFrame } = {}
	local lastTransforms: { [string]: CFrame } = {}
	local rawAnchors: { Motor6D } = {}

	for _, desc in model:GetDescendants() do
		if desc:IsA("Bone") then
			bones[desc.Name] = desc
			local relRot = root.CFrame:ToObjectSpace(desc.WorldCFrame).Rotation
			basis[desc.Name] = relRot
			basisInv[desc.Name] = relRot:Inverse()
			lastTransforms[desc.Name] = desc.Transform
		elseif desc:IsA("Motor6D") and desc:GetAttribute("SkinAnchor") ~= nil then
			table.insert(rawAnchors, desc)
			if jointParts and desc.Part1 then
				jointParts[desc.Name] = desc.Part1
			end
		end
	end

	local anchorBindings: { AnchorBinding } = {}
	for _, motor in rawAnchors do
		local joint = motor:GetAttribute("SkinAnchor")
		if typeof(joint) == "string" then
			if jointParts and motor.Part1 and not jointParts[joint] then
				jointParts[joint] = motor.Part1
			end
			local b = bones[joint]
			local axInv = basisInv[joint]
			if b and axInv then
				table.insert(anchorBindings, {
					Motor = motor,
					Bone = b,
					AxisInv = axInv,
				})
			end
		end
	end

	local seen: { [string]: boolean } = {}
	local joints: { string } = {}
	for _, clip in data do
		for _, joint in clip.Joints do
			if not seen[joint] and bones[joint] then
				seen[joint] = true
				table.insert(joints, joint)
			end
		end
	end

	rigs[motors] = {
		Model = model,
		Root = root,
		Clips = data,
		Bones = bones,
		Basis = basis,
		BasisInv = basisInv,
		LastTransforms = lastTransforms,
		Joints = joints,
		AnchorBindings = anchorBindings,
		Cycle = 0,
		CachedScale = model:GetScale(),
		ScaleRefreshTick = 0,
	}
	return true
end

function SkinAnimationSampler.Unbind(motors: { [string]: Motor6D })
	rigs[motors] = nil
end

--[[
    Advance animation by 1 render frame and sync `SkinAnchor_*` Motor6Ds on the exact same frame.
      - `speed`: 0..1 normalized locomotion blend (Idle -> Fast)
      - `attack`:
          * < 0 : Hold-Charge progress (-0.01 .. -1.00) -> plays `Charge1_5s`
          * > 0 : Active attack/skill normalized progress (0 .. 1)
          * == 0: Locomotion only
      - `variant`: 1..3 melee combos, 4 = `SkillCast`
      - `ranged`: true -> plays `RangedFire` instead of melee combo
      - `dt`: scaled frame delta (multiply by 0.14 during hitstop!)
]]
function SkinAnimationSampler.Step(
	motors: { [string]: Motor6D },
	phase: number,
	speed: number,
	attack: number,
	variant: number?,
	ranged: boolean?,
	dt: number?,
	skipAnchors: boolean?
): boolean
	local rig = rigs[motors]
	if not rig or not rig.Root.Parent then
		return false
	end

	local idle = rig.Clips.SwimIdle or rig.Clips.Idle
	local fast = rig.Clips.SwimFast or rig.Clips.Run or idle
	if not idle then
		return false
	end

	local mix = ease((speed - 0.16) / 0.82)
	rig.ScaleRefreshTick += 1
	if rig.ScaleRefreshTick >= 12 then
		rig.ScaleRefreshTick = 0
		rig.CachedScale = rig.Model:GetScale()
	end

	local cycle = (phase / (2 * math.pi)) % 1
	if dt and dt > 0 then
		local duration = idle.Duration + (fast.Duration - idle.Duration) * mix
		local rate = (math.clamp(rig.CachedScale, 0.4, 5.0) ^ -0.12) / math.max(0.05, duration)
		cycle = (rig.Cycle + dt * rate) % 1
		rig.Cycle = cycle
	end

	local action: ClipSample? = nil
	local progress = 0.0
	local weight = 0.0
	if attack < -1e-4 then
		action = rig.Clips.Charge1_5s
		progress = math.clamp((-attack - 0.15) / 0.85, 0, 1)
		weight = 0.92 * ease(progress / 0.22)
	elseif attack > 1e-4 then
		progress = math.clamp(attack, 0, 1)
		if variant == 4 then
			action = rig.Clips.SkillCast
			weight = 0.85 * ease(progress / 0.08) * ease((1 - progress) / 0.16)
		else
			local clipName = if ranged then "RangedFire" else ATTACK_CLIPS[math.clamp(variant or 1, 1, 3)]
			action = rig.Clips[clipName]
			weight = ease(progress / 0.08) * ease((1 - progress) / 0.14)
		end
	end

	local blend = if dt then math.clamp(1 - math.exp(-dt * 26), 0.12, 1.0) else 1.0

	for _, joint in rig.Joints do
		local pIdle = sampleClip(idle, joint, cycle, true)
		local pose = if mix > 1e-3 and fast ~= idle
			then pIdle:Lerp(sampleClip(fast, joint, cycle, true), mix)
			else pIdle

		if action and weight > 1e-3 then
			pose = pose:Lerp(sampleClip(action, joint, progress, false), weight)
		end

		local bone = rig.Bones[joint]
		local axis = rig.Basis[joint]
		local axisInv = rig.BasisInv[joint]
		if bone and axis and axisInv then
			pose = axisInv * pose * axis
			local prev = rig.LastTransforms[joint] or CFrame.identity
			local target = if blend >= 0.999 then pose else prev:Lerp(pose, blend)
			local p = target.Position
			if p.X == p.X and p.Y == p.Y and p.Z == p.Z and p.Magnitude < 200 then
				rig.LastTransforms[joint] = target
				bone.Transform = target
			end
		end
	end

	-- Same-frame Bone-Proxy synchronization for zero-lag VFX & Trail attachment!
	if not skipAnchors then
		local rootCf = rig.Root.CFrame
		for _, ab in rig.AnchorBindings do
			ab.Motor.C0 = rootCf:ToObjectSpace(ab.Bone.TransformedWorldCFrame) * ab.AxisInv
		end
	end

	return true
end

return SkinAnimationSampler
