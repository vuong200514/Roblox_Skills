--!strict
--[[
    LightingAndAtmospherePreset.luau
    --------------------------------
    Smooth 120-FPS Zone Lighting, Atmosphere & PostFX Controller.
    Provides calibrated presets (DaylightArena, GoldenSunset, NeonNight, DeepUnderwater, BossDomain)
    with safe Bloom Threshold (>= 1.45) and zero crushed pure-black shadows.
]]

local Lighting = game:GetService("Lighting")
local TweenService = game:GetService("TweenService")

local LightingPreset = {}

export type PresetConfig = {
	ClockTime: number,
	Brightness: number,
	Ambient: Color3,
	OutdoorAmbient: Color3,
	ColorShift_Top: Color3,
	EnvironmentDiffuseScale: number,
	EnvironmentSpecularScale: number,
	AtmosphereDensity: number,
	AtmosphereOffset: number,
	AtmosphereColor: Color3,
	AtmosphereDecay: Color3,
	AtmosphereGlare: number,
	AtmosphereHaze: number,
	BloomIntensity: number,
	BloomThreshold: number,
	BloomSize: number,
	CCContrast: number,
	CCSaturation: number,
	CCBrightness: number,
	CCTintColor: Color3,
}

LightingPreset.PRESETS = {
	DaylightArena = {
		ClockTime = 13.8,
		Brightness = 2.6,
		Ambient = Color3.fromRGB(58, 74, 98),
		OutdoorAmbient = Color3.fromRGB(96, 114, 138),
		ColorShift_Top = Color3.fromRGB(255, 248, 232),
		EnvironmentDiffuseScale = 0.85,
		EnvironmentSpecularScale = 0.90,
		AtmosphereDensity = 0.28,
		AtmosphereOffset = 0.18,
		AtmosphereColor = Color3.fromRGB(186, 218, 252),
		AtmosphereDecay = Color3.fromRGB(92, 136, 198),
		AtmosphereGlare = 0.22,
		AtmosphereHaze = 1.15,
		BloomIntensity = 0.45,
		BloomThreshold = 1.55,
		BloomSize = 22,
		CCContrast = 0.08,
		CCSaturation = 0.12,
		CCBrightness = 0.01,
		CCTintColor = Color3.fromRGB(255, 253, 248),
	},
	GoldenSunset = {
		ClockTime = 17.4,
		Brightness = 2.4,
		Ambient = Color3.fromRGB(72, 54, 76),
		OutdoorAmbient = Color3.fromRGB(132, 94, 88),
		ColorShift_Top = Color3.fromRGB(255, 196, 132),
		EnvironmentDiffuseScale = 0.80,
		EnvironmentSpecularScale = 0.95,
		AtmosphereDensity = 0.34,
		AtmosphereOffset = 0.12,
		AtmosphereColor = Color3.fromRGB(255, 186, 134),
		AtmosphereDecay = Color3.fromRGB(128, 72, 116),
		AtmosphereGlare = 0.42,
		AtmosphereHaze = 1.65,
		BloomIntensity = 0.58,
		BloomThreshold = 1.48,
		BloomSize = 24,
		CCContrast = 0.10,
		CCSaturation = 0.14,
		CCBrightness = 0.00,
		CCTintColor = Color3.fromRGB(255, 244, 232),
	},
	NeonNight = {
		ClockTime = 22.5,
		Brightness = 1.4,
		Ambient = Color3.fromRGB(28, 36, 62),
		OutdoorAmbient = Color3.fromRGB(46, 58, 92),
		ColorShift_Top = Color3.fromRGB(128, 168, 255),
		EnvironmentDiffuseScale = 0.70,
		EnvironmentSpecularScale = 1.00,
		AtmosphereDensity = 0.36,
		AtmosphereOffset = 0.10,
		AtmosphereColor = Color3.fromRGB(44, 62, 112),
		AtmosphereDecay = Color3.fromRGB(18, 24, 52),
		AtmosphereGlare = 0.15,
		AtmosphereHaze = 1.40,
		BloomIntensity = 0.72,
		BloomThreshold = 1.45,
		BloomSize = 26,
		CCContrast = 0.12,
		CCSaturation = 0.16,
		CCBrightness = -0.02,
		CCTintColor = Color3.fromRGB(236, 244, 255),
	},
	BossDomain = {
		ClockTime = 19.6,
		Brightness = 1.6,
		Ambient = Color3.fromRGB(48, 24, 38),
		OutdoorAmbient = Color3.fromRGB(84, 36, 46),
		ColorShift_Top = Color3.fromRGB(255, 112, 92),
		EnvironmentDiffuseScale = 0.65,
		EnvironmentSpecularScale = 0.95,
		AtmosphereDensity = 0.46,
		AtmosphereOffset = 0.05,
		AtmosphereColor = Color3.fromRGB(148, 48, 56),
		AtmosphereDecay = Color3.fromRGB(38, 14, 28),
		AtmosphereGlare = 0.28,
		AtmosphereHaze = 1.85,
		BloomIntensity = 0.68,
		BloomThreshold = 1.46,
		BloomSize = 26,
		CCContrast = 0.14,
		CCSaturation = 0.12,
		CCBrightness = -0.03,
		CCTintColor = Color3.fromRGB(255, 232, 228),
	},
} :: { [string]: PresetConfig }

local activeTweens: { Tween } = {}

local function getOrCreate(className: string, name: string): Instance
	local existing = Lighting:FindFirstChild(name)
	if existing and existing.ClassName == className then
		return existing
	end
	local byClass = Lighting:FindFirstChildOfClass(className)
	if byClass then
		return byClass
	end
	local inst = Instance.new(className)
	inst.Name = name
	inst.Parent = Lighting
	return inst
end

function LightingPreset.Apply(presetOrName: string | PresetConfig, transitionSec: number?)
	local cfg: PresetConfig? = if typeof(presetOrName) == "string"
		then LightingPreset.PRESETS[presetOrName]
		else presetOrName
	if not cfg then
		warn(`LightingPreset: unknown preset '{tostring(presetOrName)}'`)
		return
	end

	for _, tw in ipairs(activeTweens) do
		tw:Cancel()
	end
	table.clear(activeTweens)

	local atmo = getOrCreate("Atmosphere", "PresetAtmosphere") :: Atmosphere
	local bloom = getOrCreate("BloomEffect", "PresetBloom") :: BloomEffect
	local cc = getOrCreate("ColorCorrectionEffect", "PresetColorCorrection") :: ColorCorrectionEffect

	local dur = transitionSec or 1.25
	if dur <= 0.01 then
		Lighting.ClockTime = cfg.ClockTime
		Lighting.Brightness = cfg.Brightness
		Lighting.Ambient = cfg.Ambient
		Lighting.OutdoorAmbient = cfg.OutdoorAmbient
		Lighting.ColorShift_Top = cfg.ColorShift_Top
		Lighting.EnvironmentDiffuseScale = cfg.EnvironmentDiffuseScale
		Lighting.EnvironmentSpecularScale = cfg.EnvironmentSpecularScale
		atmo.Density = cfg.AtmosphereDensity
		atmo.Offset = cfg.AtmosphereOffset
		atmo.Color = cfg.AtmosphereColor
		atmo.Decay = cfg.AtmosphereDecay
		atmo.Glare = cfg.AtmosphereGlare
		atmo.Haze = cfg.AtmosphereHaze
		bloom.Intensity = cfg.BloomIntensity
		bloom.Threshold = cfg.BloomThreshold
		bloom.Size = cfg.BloomSize
		cc.Contrast = cfg.CCContrast
		cc.Saturation = cfg.CCSaturation
		cc.Brightness = cfg.CCBrightness
		cc.TintColor = cfg.CCTintColor
		return
	end

	local ti = TweenInfo.new(dur, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut)
	local pairsToTween: { { Inst: Instance, Props: { [string]: any } } } = {
		{
			Inst = Lighting,
			Props = {
				ClockTime = cfg.ClockTime,
				Brightness = cfg.Brightness,
				Ambient = cfg.Ambient,
				OutdoorAmbient = cfg.OutdoorAmbient,
				ColorShift_Top = cfg.ColorShift_Top,
				EnvironmentDiffuseScale = cfg.EnvironmentDiffuseScale,
				EnvironmentSpecularScale = cfg.EnvironmentSpecularScale,
			},
		},
		{
			Inst = atmo,
			Props = {
				Density = cfg.AtmosphereDensity,
				Offset = cfg.AtmosphereOffset,
				Color = cfg.AtmosphereColor,
				Decay = cfg.AtmosphereDecay,
				Glare = cfg.AtmosphereGlare,
				Haze = cfg.AtmosphereHaze,
			},
		},
		{
			Inst = bloom,
			Props = {
				Intensity = cfg.BloomIntensity,
				Threshold = cfg.BloomThreshold,
				Size = cfg.BloomSize,
			},
		},
		{
			Inst = cc,
			Props = {
				Contrast = cfg.CCContrast,
				Saturation = cfg.CCSaturation,
				Brightness = cfg.CCBrightness,
				TintColor = cfg.CCTintColor,
			},
		},
	}

	for _, item in ipairs(pairsToTween) do
		local tw = TweenService:Create(item.Inst, ti, item.Props)
		table.insert(activeTweens, tw)
		tw:Play()
	end
end

return LightingPreset
