--!strict
--!native
--[[
	NativeR15ClipsV3Driver.luau (Reusable Production Template)
	----------------------------------------------------------
	120-FPS Zero-Allocation Native Roblox R15 Avatar Driver for Blender-authored int16 ClipsV3 packs.
	Preserves 100% of players' own Roblox R15 avatars (clothes, hair, hats, faces, Layered Clothing,
	accessories) while supporting BOTH modern R15 `AnimationConstraint` and classic `Motor6D`.

	Key Guarantees:
	  - Exact pure-3x3 int16 ClipsV3 decoding (PosScale=2048, QuatScale=32767) via EncodingService.
	  - Telescoping +-ARM_APOSE_DEG arm rest compensation (zero chest clipping / zero elbow skew).
	  - Exact YZ-plane X-Mirroring (swaps *_L <-> *_R, negates Pelvis X & quaternion qy/qz).
	  - Runs in RunService.Stepped (strictly AFTER Roblox Animator, BEFORE physics/render -> 0 flicker).
	  - Transition-only crossfade (blend = 1.0 in steady state -> razor-sharp 1:1 keyframes, zero lag).
	  - Event-driven DescendantAdded + HipHeight listeners survive ApplyDescription() seamlessly.
]]

local EncodingService = game:GetService("EncodingService")
local RunService = game:GetService("RunService")

export type ClipEntry = {
	Count: number,
	Duration: number,
	Looped: boolean,
	Data: string,
}

export type ClipPack = {
	Joints: { string },
	PosScale: number?,
	QuatScale: number?,
	Clips: { [string]: ClipEntry },
}

export type DecodedClip = {
	Name: string,
	Count: number,
	Duration: number,
	Looped: boolean,
	Buf: buffer,
}

export type MappedAction = {
	clip: string,
	mirror: boolean?,
	speed: number?,
	holdCap: number?,
}

export type RigHandle = {
	setLocomotion: (clipName: string, speed: number, isIdle: boolean?) -> (),
	playAction: (clipName: string?, startTime: number?, speed: number?) -> boolean,
	isActionPlaying: () -> boolean,
	destroy: () -> (),
}

type R15Joint = Motor6D | AnimationConstraint

type ActiveRig = {
	character: Model,
	rootPart: BasePart,
	humanoid: Humanoid,
	motors: { [string]: R15Joint },
	c0Rot: { [string]: CFrame },
	c0RotInv: { [string]: CFrame },
	hasNonIdC0: { [string]: boolean },
	lastTransforms: { [string]: CFrame },
	descConn: RBXScriptConnection?,
	hipConn: RBXScriptConnection?,
	posScale: number,
	locoClip: string,
	locoTime: number,
	locoSpeed: number,
	isIdle: boolean,
	idleHoldSeconds: number,
	transitionRemain: number,
	actionClip: string?,
	actionMirror: boolean,
	actionTime: number,
	actionSpeed: number,
	actionHoldCap: number?,
	actionWeight: number,
	blendRate: number,
	destroyed: boolean,
}

local R15_MOTOR_NAMES: { [string]: boolean } = {
	Root = true,
	Waist = true,
	Neck = true,
	LeftShoulder = true,
	LeftElbow = true,
	LeftWrist = true,
	RightShoulder = true,
	RightElbow = true,
	RightWrist = true,
	LeftHip = true,
	LeftKnee = true,
	LeftAnkle = true,
	RightHip = true,
	RightKnee = true,
	RightAnkle = true,
}

local Driver = {}

export type DriverConfig = {
	Packs: { ClipPack },
	ActionMap: { [string]: MappedAction },
	DefaultIdle: string?,
	ReferenceHipHeight: number?, -- Default: 2.1924 (standard Blocky R15)
	ArmAPoseDeg: number?, -- Default: 16 (match your Blender authoring rig A-pose angle)
}

function Driver.create(config: DriverConfig)
	local packs = config.Packs
	local actionMap = config.ActionMap
	local defaultIdle = config.DefaultIdle or "Idle"
	local refHipHeight = config.ReferenceHipHeight or 2.1924
	local armRad = math.rad(config.ArmAPoseDeg or 16)

	local ARM_REST_R = CFrame.Angles(0, 0, armRad)
	local ARM_REST_R_INV = ARM_REST_R:Inverse()
	local ARM_REST_L = CFrame.Angles(0, 0, -armRad)
	local ARM_REST_L_INV = ARM_REST_L:Inverse()

	local firstPack = packs[1]
	local JOINTS = firstPack.Joints
	local JOINT_COUNT = #JOINTS
	local FRAME_BYTES = 6 + JOINT_COUNT * 8
	local POS_INV_SCALE = 1 / (firstPack.PosScale or 2048)
	local QUAT_INV_SCALE = 1 / (firstPack.QuatScale or 32767)

	local JOINT_IDX: { [string]: number } = {}
	local MIRROR_INDEX: { number } = table.create(JOINT_COUNT)
	for i, name in JOINTS do
		JOINT_IDX[name] = i
	end
	for i, name in JOINTS do
		local swapped: string? = nil
		if string.sub(name, -2) == "_L" then
			swapped = string.sub(name, 1, -3) .. "_R"
		elseif string.sub(name, -2) == "_R" then
			swapped = string.sub(name, 1, -3) .. "_L"
		end
		MIRROR_INDEX[i] = if swapped and JOINT_IDX[swapped] then JOINT_IDX[swapped] else i
	end

	local IDX_PELVIS = JOINT_IDX.Pelvis
	local IDX_SPINE_01 = JOINT_IDX.Spine_01
	local IDX_SPINE_02 = JOINT_IDX.Spine_02
	local IDX_SPINE_03 = JOINT_IDX.Spine_03
	local IDX_NECK_01 = JOINT_IDX.Neck_01
	local IDX_NECK_02 = JOINT_IDX.Neck_02
	local IDX_HEAD = JOINT_IDX.Head
	local IDX_CLAV_L = JOINT_IDX.Clavicle_L
	local IDX_UARM_L = JOINT_IDX.UpperArm_L
	local IDX_FARM_L = JOINT_IDX.Forearm_L
	local IDX_HAND_L = JOINT_IDX.Hand_L
	local IDX_CLAV_R = JOINT_IDX.Clavicle_R
	local IDX_UARM_R = JOINT_IDX.UpperArm_R
	local IDX_FARM_R = JOINT_IDX.Forearm_R
	local IDX_HAND_R = JOINT_IDX.Hand_R
	local IDX_THIGH_L = JOINT_IDX.Thigh_L
	local IDX_SHIN_L = JOINT_IDX.Shin_L
	local IDX_FOOT_L = JOINT_IDX.Foot_L
	local IDX_THIGH_R = JOINT_IDX.Thigh_R
	local IDX_SHIN_R = JOINT_IDX.Shin_R
	local IDX_FOOT_R = JOINT_IDX.Foot_R

	local clipsByName: { [string]: DecodedClip }? = nil
	local function getClips(): { [string]: DecodedClip }
		if clipsByName then
			return clipsByName
		end
		local map: { [string]: DecodedClip } = {}
		for _, pack in packs do
			for name, entry in pack.Clips do
				map[name] = {
					Name = name,
					Count = entry.Count,
					Duration = math.max(0.05, entry.Duration),
					Looped = entry.Looped == true,
					Buf = EncodingService:Base64Decode(buffer.fromstring(entry.Data)),
				}
			end
		end
		clipsByName = map
		return map
	end

	local function samplePelvisPos(clip: DecodedClip, i0: number, i1: number, frac: number, mirror: boolean): Vector3
		local buf = clip.Buf
		local o0 = i0 * FRAME_BYTES
		local px0 = buffer.readi16(buf, o0) * POS_INV_SCALE
		local py0 = buffer.readi16(buf, o0 + 2) * POS_INV_SCALE
		local pz0 = buffer.readi16(buf, o0 + 4) * POS_INV_SCALE
		if i0 == i1 or frac <= 1e-4 then
			return Vector3.new(if mirror then -px0 else px0, py0, pz0)
		end
		local o1 = i1 * FRAME_BYTES
		local px = px0 + (buffer.readi16(buf, o1) * POS_INV_SCALE - px0) * frac
		local py = py0 + (buffer.readi16(buf, o1 + 2) * POS_INV_SCALE - py0) * frac
		local pz = pz0 + (buffer.readi16(buf, o1 + 4) * POS_INV_SCALE - pz0) * frac
		return Vector3.new(if mirror then -px else px, py, pz)
	end

	local function sampleBoneQuat(
		clip: DecodedClip,
		i0: number,
		i1: number,
		frac: number,
		jointIdx: number,
		mirror: boolean
	): (number, number, number, number)
		local buf = clip.Buf
		local srcIdx = if mirror then MIRROR_INDEX[jointIdx] else jointIdx
		local jOff = 6 + (srcIdx - 1) * 8
		local o0 = i0 * FRAME_BYTES + jOff
		local qx0 = buffer.readi16(buf, o0) * QUAT_INV_SCALE
		local qy0 = buffer.readi16(buf, o0 + 2) * QUAT_INV_SCALE
		local qz0 = buffer.readi16(buf, o0 + 4) * QUAT_INV_SCALE
		local qw0 = buffer.readi16(buf, o0 + 6) * QUAT_INV_SCALE
		if i0 ~= i1 and frac > 1e-4 then
			local o1 = i1 * FRAME_BYTES + jOff
			local qx1 = buffer.readi16(buf, o1) * QUAT_INV_SCALE
			local qy1 = buffer.readi16(buf, o1 + 2) * QUAT_INV_SCALE
			local qz1 = buffer.readi16(buf, o1 + 4) * QUAT_INV_SCALE
			local qw1 = buffer.readi16(buf, o1 + 6) * QUAT_INV_SCALE
			if qx0 * qx1 + qy0 * qy1 + qz0 * qz1 + qw0 * qw1 < 0 then
				qx1, qy1, qz1, qw1 = -qx1, -qy1, -qz1, -qw1
			end
			qx0 += (qx1 - qx0) * frac
			qy0 += (qy1 - qy0) * frac
			qz0 += (qz1 - qz0) * frac
			qw0 += (qw1 - qw0) * frac
			local mag = math.sqrt(qx0 * qx0 + qy0 * qy0 + qz0 * qz0 + qw0 * qw0)
			if mag > 1e-5 then
				local inv = 1 / mag
				qx0, qy0, qz0, qw0 = qx0 * inv, qy0 * inv, qz0 * inv, qw0 * inv
			else
				qx0, qy0, qz0, qw0 = 0, 0, 0, 1
			end
		end
		if mirror then
			return qx0, -qy0, -qz0, qw0
		end
		return qx0, qy0, qz0, qw0
	end

	local function sampleJointCf(
		loco: DecodedClip,
		li0: number,
		li1: number,
		lfrac: number,
		actClip: DecodedClip?,
		ai0: number,
		ai1: number,
		afrac: number,
		actW: number,
		actMirror: boolean,
		jointIdx: number?
	): CFrame
		if jointIdx == nil then
			return CFrame.identity
		end
		if actClip ~= nil and actW >= 0.999 then
			local aqx, aqy, aqz, aqw = sampleBoneQuat(actClip, ai0, ai1, afrac, jointIdx, actMirror)
			return CFrame.new(0, 0, 0, aqx, aqy, aqz, aqw)
		end
		local lqx, lqy, lqz, lqw = sampleBoneQuat(loco, li0, li1, lfrac, jointIdx, false)
		local cf = CFrame.new(0, 0, 0, lqx, lqy, lqz, lqw)
		if actClip ~= nil and actW > 1e-3 then
			local aqx, aqy, aqz, aqw = sampleBoneQuat(actClip, ai0, ai1, afrac, jointIdx, actMirror)
			cf = cf:Lerp(CFrame.new(0, 0, 0, aqx, aqy, aqz, aqw), actW)
		end
		return cf
	end

	local function frameIndicesFor(clip: DecodedClip, tSec: number): (number, number, number)
		local lastIdx = math.max(0, clip.Count - 1)
		if lastIdx == 0 then
			return 0, 0, 0
		end
		local norm = if clip.Looped then (tSec / clip.Duration) % 1 else math.clamp(tSec / clip.Duration, 0, 1)
		local f = norm * lastIdx
		local i0 = math.floor(f)
		return i0, math.min(i0 + 1, lastIdx), f - i0
	end

	local function bindMotor(rig: ActiveRig, inst: Instance)
		local isMotor = inst:IsA("Motor6D")
		local isAnimConstraint = inst:IsA("AnimationConstraint")
		if not isMotor and not isAnimConstraint then
			return
		end
		local name = inst.Name
		if not R15_MOTOR_NAMES[name] then
			return
		end
		local joint: R15Joint = inst :: any
		rig.motors[name] = joint
		local rot = CFrame.identity
		if name ~= "Neck" then
			if isMotor then
				rot = (inst :: Motor6D).C0.Rotation
			else
				local att0 = (inst :: AnimationConstraint).Attachment0
				if att0 then
					rot = att0.CFrame.Rotation
				end
			end
		end
		local rx, ry, rz = rot:ToEulerAnglesXYZ()
		local nonId = (math.abs(rx) + math.abs(ry) + math.abs(rz)) > 1e-3
		rig.hasNonIdC0[name] = nonId
		if nonId then
			rig.c0Rot[name] = rot
			rig.c0RotInv[name] = rot:Inverse()
		end
		local prev = rig.lastTransforms[name]
		if prev then
			joint.Transform = prev
		end
	end

	local function applyMotor(rig: ActiveRig, motorName: string, targetCf: CFrame, blend: number)
		local motor = rig.motors[motorName]
		if not motor or not motor.Parent then
			return
		end
		local mapped = if rig.hasNonIdC0[motorName]
			then rig.c0RotInv[motorName] * targetCf * rig.c0Rot[motorName]
			else targetCf
		local prev = rig.lastTransforms[motorName]
		local finalCf = if prev and blend < 0.999 then prev:Lerp(mapped, blend) else mapped
		local tp = finalCf.Position
		if tp.X == tp.X and tp.Y == tp.Y and tp.Z == tp.Z and tp.Magnitude < 32 then
			rig.lastTransforms[motorName] = finalCf
			motor.Transform = finalCf
		end
	end

	local activeRigs: { [Model]: ActiveRig } = {}
	local steppedConn: RBXScriptConnection? = nil

	local function cleanupRig(rig: ActiveRig)
		if rig.destroyed then
			return
		end
		rig.destroyed = true
		activeRigs[rig.character] = nil
		if rig.descConn then
			rig.descConn:Disconnect()
			rig.descConn = nil
		end
		if rig.hipConn then
			rig.hipConn:Disconnect()
			rig.hipConn = nil
		end
		table.clear(rig.motors)
		table.clear(rig.lastTransforms)
	end

	local function stepRig(rig: ActiveRig, dt: number)
		if rig.destroyed or not rig.character.Parent or not rig.rootPart.Parent or not rig.humanoid.Parent then
			cleanupRig(rig)
			return
		end
		local clips = getClips()
		local loco = clips[rig.locoClip] or clips[defaultIdle]
		if not loco then
			return
		end
		if rig.isIdle then
			rig.idleHoldSeconds += dt
		end

		rig.locoTime = (rig.locoTime + dt * rig.locoSpeed) % loco.Duration
		local li0, li1, lfrac = frameIndicesFor(loco, rig.locoTime)

		local actClip: DecodedClip? = nil
		local ai0, ai1, afrac = 0, 0, 0
		if rig.actionClip ~= nil then
			actClip = clips[rig.actionClip]
			if actClip then
				rig.actionTime += dt * rig.actionSpeed
				if rig.actionHoldCap ~= nil then
					rig.actionTime = math.min(rig.actionTime, actClip.Duration * rig.actionHoldCap)
					rig.actionWeight = math.min(1, rig.actionWeight + dt * 16)
				elseif rig.actionTime >= actClip.Duration then
					rig.actionClip = nil
					rig.actionHoldCap = nil
					rig.actionWeight = 0
					rig.transitionRemain = 0.12
					actClip = nil
				else
					local rem = actClip.Duration - rig.actionTime
					local fadeOut = if rem < 0.16 then math.clamp(rem / 0.16, 0, 1) else 1
					rig.actionWeight = math.min(fadeOut, rig.actionWeight + dt * 18)
				end
				if actClip then
					ai0, ai1, afrac = frameIndicesFor(actClip, rig.actionTime)
				end
			else
				rig.actionClip = nil
				rig.actionWeight = 0
			end
		else
			rig.actionWeight = 0
		end

		-- Transition-only crossfade: blend = 1.0 during steady playback (zero low-pass lag!)
		local blend = 1.0
		if rig.transitionRemain > 0 then
			rig.transitionRemain = math.max(0, rig.transitionRemain - dt)
			blend = math.clamp(1 - math.exp(-dt * rig.blendRate), 0.10, 1.0)
		end

		local actW = rig.actionWeight
		local actMirror = rig.actionMirror
		local posScale = rig.posScale

		local pPos = samplePelvisPos(loco, li0, li1, lfrac, false) * posScale
		if actClip and actW > 1e-3 then
			pPos = pPos:Lerp(samplePelvisPos(actClip, ai0, ai1, afrac, actMirror) * posScale, actW)
		end
		local pelvRot = sampleJointCf(loco, li0, li1, lfrac, actClip, ai0, ai1, afrac, actW, actMirror, IDX_PELVIS)
		applyMotor(rig, "Root", CFrame.new(pPos.X, pPos.Y, pPos.Z) * pelvRot, blend)

		local s1 = sampleJointCf(loco, li0, li1, lfrac, actClip, ai0, ai1, afrac, actW, actMirror, IDX_SPINE_01)
		local s2 = sampleJointCf(loco, li0, li1, lfrac, actClip, ai0, ai1, afrac, actW, actMirror, IDX_SPINE_02)
		local s3 = sampleJointCf(loco, li0, li1, lfrac, actClip, ai0, ai1, afrac, actW, actMirror, IDX_SPINE_03)
		applyMotor(rig, "Waist", s1 * s2 * s3, blend)

		local n1 = sampleJointCf(loco, li0, li1, lfrac, actClip, ai0, ai1, afrac, actW, actMirror, IDX_NECK_01)
		local n2 = sampleJointCf(loco, li0, li1, lfrac, actClip, ai0, ai1, afrac, actW, actMirror, IDX_NECK_02)
		local hd = sampleJointCf(loco, li0, li1, lfrac, actClip, ai0, ai1, afrac, actW, actMirror, IDX_HEAD)
		applyMotor(rig, "Neck", n1 * n2 * hd, blend)

		local clL = sampleJointCf(loco, li0, li1, lfrac, actClip, ai0, ai1, afrac, actW, actMirror, IDX_CLAV_L)
		local uaL = sampleJointCf(loco, li0, li1, lfrac, actClip, ai0, ai1, afrac, actW, actMirror, IDX_UARM_L)
		local faL = sampleJointCf(loco, li0, li1, lfrac, actClip, ai0, ai1, afrac, actW, actMirror, IDX_FARM_L)
		local hnL = sampleJointCf(loco, li0, li1, lfrac, actClip, ai0, ai1, afrac, actW, actMirror, IDX_HAND_L)
		applyMotor(rig, "LeftShoulder", clL * uaL * ARM_REST_L, blend)
		applyMotor(rig, "LeftElbow", ARM_REST_L_INV * faL * ARM_REST_L, blend)
		applyMotor(rig, "LeftWrist", ARM_REST_L_INV * hnL * ARM_REST_L, blend)

		local clR = sampleJointCf(loco, li0, li1, lfrac, actClip, ai0, ai1, afrac, actW, actMirror, IDX_CLAV_R)
		local uaR = sampleJointCf(loco, li0, li1, lfrac, actClip, ai0, ai1, afrac, actW, actMirror, IDX_UARM_R)
		local faR = sampleJointCf(loco, li0, li1, lfrac, actClip, ai0, ai1, afrac, actW, actMirror, IDX_FARM_R)
		local hnR = sampleJointCf(loco, li0, li1, lfrac, actClip, ai0, ai1, afrac, actW, actMirror, IDX_HAND_R)
		applyMotor(rig, "RightShoulder", clR * uaR * ARM_REST_R, blend)
		applyMotor(rig, "RightElbow", ARM_REST_R_INV * faR * ARM_REST_R, blend)
		applyMotor(rig, "RightWrist", ARM_REST_R_INV * hnR * ARM_REST_R, blend)

		applyMotor(rig, "LeftHip", sampleJointCf(loco, li0, li1, lfrac, actClip, ai0, ai1, afrac, actW, actMirror, IDX_THIGH_L), blend)
		applyMotor(rig, "LeftKnee", sampleJointCf(loco, li0, li1, lfrac, actClip, ai0, ai1, afrac, actW, actMirror, IDX_SHIN_L), blend)
		applyMotor(rig, "LeftAnkle", sampleJointCf(loco, li0, li1, lfrac, actClip, ai0, ai1, afrac, actW, actMirror, IDX_FOOT_L), blend)
		applyMotor(rig, "RightHip", sampleJointCf(loco, li0, li1, lfrac, actClip, ai0, ai1, afrac, actW, actMirror, IDX_THIGH_R), blend)
		applyMotor(rig, "RightKnee", sampleJointCf(loco, li0, li1, lfrac, actClip, ai0, ai1, afrac, actW, actMirror, IDX_SHIN_R), blend)
		applyMotor(rig, "RightAnkle", sampleJointCf(loco, li0, li1, lfrac, actClip, ai0, ai1, afrac, actW, actMirror, IDX_FOOT_R), blend)
	end

	local function ensureSteppedLoop()
		if steppedConn then
			return
		end
		steppedConn = RunService.Stepped:Connect(function(_elapsed: number, dt: number)
			local safeDt = math.clamp(dt, 1 / 240, 0.05)
			for _, rig in activeRigs do
				stepRig(rig, safeDt)
			end
		end)
	end

	local function applyAction(rig: ActiveRig, clipName: string?, startTime: number?, speed: number?): boolean
		if rig.destroyed then
			return false
		end
		if clipName == nil then
			rig.actionClip = nil
			rig.actionHoldCap = nil
			rig.actionWeight = 0
			return true
		end
		local mapped = actionMap[clipName]
		if not mapped then
			return false
		end
		rig.actionClip = mapped.clip
		rig.actionMirror = mapped.mirror == true
		rig.actionTime = math.max(0, startTime or 0)
		rig.actionSpeed = (speed or 1.0) * (mapped.speed or 0.98)
		rig.actionHoldCap = mapped.holdCap
		rig.actionWeight = 0.25
		rig.blendRate = 22
		rig.transitionRemain = 0.08
		return true
	end

	local instance = {}

	function instance.playOnCharacter(character: Model?, clipName: string?, startTime: number?, speed: number?): boolean
		local rig = if character then activeRigs[character] else nil
		return if rig then applyAction(rig, clipName, startTime, speed) else false
	end

	function instance.attach(character: Model): RigHandle?
		if activeRigs[character] then
			return nil
		end
		local rootPart = character:FindFirstChild("HumanoidRootPart")
		local humanoid = character:FindFirstChildOfClass("Humanoid")
		if not rootPart or not rootPart:IsA("BasePart") or not humanoid or humanoid.RigType ~= Enum.HumanoidRigType.R15 then
			return nil
		end
		local initialHip = if humanoid.HipHeight > 0.5 then humanoid.HipHeight else refHipHeight
		local rig: ActiveRig = {
			character = character,
			rootPart = rootPart,
			humanoid = humanoid,
			motors = {},
			c0Rot = {},
			c0RotInv = {},
			hasNonIdC0 = {},
			lastTransforms = {},
			descConn = nil,
			hipConn = nil,
			posScale = math.clamp(initialHip / refHipHeight, 0.70, 1.40),
			locoClip = defaultIdle,
			locoTime = 0,
			locoSpeed = 0.88,
			isIdle = true,
			idleHoldSeconds = 0,
			transitionRemain = 0,
			actionClip = nil,
			actionMirror = false,
			actionTime = 0,
			actionSpeed = 0.98,
			actionHoldCap = nil,
			actionWeight = 0,
			blendRate = 18,
			destroyed = false,
		}
		for _, d in character:GetDescendants() do
			bindMotor(rig, d)
		end
		rig.descConn = character.DescendantAdded:Connect(function(d: Instance)
			bindMotor(rig, d)
		end)
		rig.hipConn = humanoid:GetPropertyChangedSignal("HipHeight"):Connect(function()
			if not rig.destroyed and humanoid.Parent and humanoid.HipHeight > 0.5 then
				rig.posScale = math.clamp(humanoid.HipHeight / refHipHeight, 0.70, 1.40)
			end
		end)

		activeRigs[character] = rig
		ensureSteppedLoop()

		return {
			setLocomotion = function(clipName: string, speed: number, isIdle: boolean?)
				if rig.destroyed then
					return
				end
				if clipName ~= rig.locoClip then
					rig.transitionRemain = 0.14
				end
				rig.locoClip = clipName
				rig.locoSpeed = speed
				rig.isIdle = isIdle == true
				if not rig.isIdle then
					rig.idleHoldSeconds = 0
				end
			end,
			playAction = function(clipName: string?, startTime: number?, speed: number?): boolean
				return applyAction(rig, clipName, startTime, speed)
			end,
			isActionPlaying = function(): boolean
				return not rig.destroyed and rig.actionClip ~= nil
			end,
			destroy = function()
				cleanupRig(rig)
			end,
		}
	end

	return instance
end

return Driver
