--!strict
-- AAA Crystal-Glass UI Design System — Targeted Micro-Motion Tokens.
-- Zero idle animations while menus are closed; always respects reduced-motion preferences.

local TweenService = game:GetService("TweenService")

local MotionTokens = {}

local reducedMotion = false

function MotionTokens.setReducedMotion(enabled: boolean)
	reducedMotion = enabled
end

function MotionTokens.isReducedMotion(): boolean
	return reducedMotion
end

MotionTokens.Duration = table.freeze({
	Open = 0.22,
	Close = 0.15,
	TabHover = 0.10,
	TabSwipe = 0.18,
	CardHover = 0.12,
	Select = 0.15,
	Equip = 0.25,
	StyleSwap = 0.30,
	XpBar = 0.40,
	MythicShimmerInterval = 2.9,
	MythicShimmerSweep = 0.65,
})

MotionTokens.Info = table.freeze({
	Open = TweenInfo.new(0.22, Enum.EasingStyle.Quart, Enum.EasingDirection.Out),
	Close = TweenInfo.new(0.15, Enum.EasingStyle.Quad, Enum.EasingDirection.In),
	TabHover = TweenInfo.new(0.10, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
	TabSwipe = TweenInfo.new(0.18, Enum.EasingStyle.Quart, Enum.EasingDirection.Out),
	CardHover = TweenInfo.new(0.12, Enum.EasingStyle.Quad, Enum.EasingDirection.Out),
	Select = TweenInfo.new(0.15, Enum.EasingStyle.Quart, Enum.EasingDirection.Out),
	Equip = TweenInfo.new(0.25, Enum.EasingStyle.Quart, Enum.EasingDirection.Out),
	StyleSwap = TweenInfo.new(0.30, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut),
	XpBar = TweenInfo.new(0.40, Enum.EasingStyle.Quart, Enum.EasingDirection.Out),
	Pop = TweenInfo.new(0.24, Enum.EasingStyle.Back, Enum.EasingDirection.Out),
})

MotionTokens.Scale = table.freeze({
	CardHover = 1.03,
	CardPress = 0.975,
	TabHover = 1.028,
	TabPress = 0.965,
	ButtonHover = 1.035,
	ButtonPress = 0.955,
})

-- Plays a single crisp directional energy sweep across a clipped container (tab switch / equip).
function MotionTokens.playEnergySweep(parent: GuiObject, sweepImageId: string, duration: number?)
	if reducedMotion or sweepImageId == "" or sweepImageId == "rbxassetid://0" then
		return
	end
	local dur = duration or MotionTokens.Duration.Equip
	local prev = parent:FindFirstChild("_EnergySweep")
	if prev then
		prev:Destroy()
	end
	local sweep = Instance.new("ImageLabel")
	sweep.Name = "_EnergySweep"
	sweep.BackgroundTransparency = 1
	sweep.Image = sweepImageId
	sweep.ImageTransparency = 0.12
	sweep.ScaleType = Enum.ScaleType.Stretch
	sweep.AnchorPoint = Vector2.new(0.5, 0.5)
	sweep.Size = UDim2.new(0.55, 0, 1.35, 0)
	sweep.Position = UDim2.fromScale(-0.32, 0.5)
	sweep.ZIndex = 40
	sweep.Parent = parent

	local tw = TweenService:Create(
		sweep,
		TweenInfo.new(dur, Enum.EasingStyle.Quart, Enum.EasingDirection.Out),
		{ Position = UDim2.fromScale(1.32, 0.5), ImageTransparency = 0.96 }
	)
	tw.Completed:Connect(function()
		if sweep.Parent then
			sweep:Destroy()
		end
	end)
	tw:Play()
end

-- Elastic pop for newly equipped checkmark hexes / confirmation badges.
function MotionTokens.playCheckPop(target: GuiObject)
	local scale = target:FindFirstChildOfClass("UIScale") or Instance.new("UIScale")
	scale.Parent = target
	if reducedMotion then
		scale.Scale = 1
		return
	end
	scale.Scale = 0.35
	TweenService:Create(scale, MotionTokens.Info.Pop, { Scale = 1.0 }):Play()
end

return MotionTokens
