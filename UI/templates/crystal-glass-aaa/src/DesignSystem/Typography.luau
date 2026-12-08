--!strict
-- AAA Crystal-Glass UI Design System — Typography Hierarchy & Broadcast Text Depth.
-- WARNING (Anti-Tofu Rule): Montserrat & TitilliumWeb DO NOT contain Unicode emojis/symbols!
-- Always use uploaded tintable vector PNG ImageLabels for icons; keep text strictly ASCII/localized.

local ColorTokens = require(script.Parent.ColorTokens)

export type TextRole =
	"ScreenTitle"
	| "SectionHeading"
	| "StageHeading"
	| "CardTitle"
	| "TabLabel"
	| "ActionButton"
	| "Body"
	| "Rarity"
	| "RoleTag"
	| "Numeric"
	| "Micro"

export type TextDepthMode = "DarkDrop" | "LightEtch" | "GlowRim"

type RoleSpec = {
	fontFace: Font,
	size: number,
	minSize: number,
	maxSize: number,
	color: Color3,
}

local Typography = {}

local MONTSERRAT = "rbxasset://fonts/families/Montserrat.json"
local TITILLIUM = "rbxasset://fonts/families/TitilliumWeb.json"

Typography.Faces = table.freeze({
	DisplayItalic = Font.new(MONTSERRAT, Enum.FontWeight.ExtraBold, Enum.FontStyle.Italic),
	HeadingItalic = Font.new(MONTSERRAT, Enum.FontWeight.Bold, Enum.FontStyle.Italic),
	SemiBold = Font.new(MONTSERRAT, Enum.FontWeight.SemiBold, Enum.FontStyle.Normal),
	Bold = Font.new(MONTSERRAT, Enum.FontWeight.Bold, Enum.FontStyle.Normal),
	ExtraBold = Font.new(MONTSERRAT, Enum.FontWeight.ExtraBold, Enum.FontStyle.Normal),
	Medium = Font.new(MONTSERRAT, Enum.FontWeight.Medium, Enum.FontStyle.Normal),
	NumericBold = Font.new(TITILLIUM, Enum.FontWeight.Bold, Enum.FontStyle.Normal),
	NumericExtra = Font.new(TITILLIUM, Enum.FontWeight.ExtraBold, Enum.FontStyle.Italic),
})

-- Calibrated for 1180x680 virtual reference canvas (scales proportionally via UIScale)
local ROLES: { [TextRole]: RoleSpec } = {
	ScreenTitle = { fontFace = Typography.Faces.DisplayItalic, size = 24, minSize = 16, maxSize = 36, color = ColorTokens.InkPrimary },
	SectionHeading = { fontFace = Typography.Faces.DisplayItalic, size = 22, minSize = 15, maxSize = 32, color = ColorTokens.InkPrimary },
	StageHeading = { fontFace = Typography.Faces.HeadingItalic, size = 15, minSize = 12, maxSize = 22, color = ColorTokens.InkInverse },
	CardTitle = { fontFace = Typography.Faces.Bold, size = 15, minSize = 11, maxSize = 22, color = ColorTokens.InkPrimary },
	TabLabel = { fontFace = Typography.Faces.HeadingItalic, size = 14, minSize = 11, maxSize = 20, color = ColorTokens.InkPrimary },
	ActionButton = { fontFace = Typography.Faces.Bold, size = 14, minSize = 11, maxSize = 20, color = ColorTokens.InkInverse },
	Body = { fontFace = Typography.Faces.Medium, size = 13, minSize = 11, maxSize = 18, color = ColorTokens.InkSecondary },
	Rarity = { fontFace = Typography.Faces.SemiBold, size = 11, minSize = 10, maxSize = 15, color = ColorTokens.InkPrimary },
	RoleTag = { fontFace = Typography.Faces.SemiBold, size = 11, minSize = 10, maxSize = 15, color = ColorTokens.InkInverseSoft },
	Numeric = { fontFace = Typography.Faces.NumericBold, size = 16, minSize = 12, maxSize = 26, color = ColorTokens.InkPrimary },
	Micro = { fontFace = Typography.Faces.Medium, size = 11, minSize = 10, maxSize = 15, color = ColorTokens.InkMuted },
}

function Typography.apply(
	label: TextLabel | TextButton,
	role: TextRole,
	overrideColor: Color3?,
	overrideSize: number?
)
	local spec = ROLES[role]
	label.FontFace = spec.fontFace
	label.TextSize = overrideSize or spec.size
	label.TextColor3 = overrideColor or spec.color

	local existing = label:FindFirstChildOfClass("UITextSizeConstraint")
	local constraint = existing or Instance.new("UITextSizeConstraint")
	constraint.MinTextSize = spec.minSize
	constraint.MaxTextSize = spec.maxSize
	constraint.Parent = label
end

-- Crisp broadcast optical text contour (never muddy thick outlines!).
--   "DarkDrop":  White/light ink on dark or vibrant colored fills.
--   "LightEtch": Deep navy ink on bright translucent frosted-glass backgrounds.
--   "GlowRim":   Holographic/energy cyan highlight accents.
function Typography.applyTextDepth(label: TextLabel | TextButton, mode: TextDepthMode?)
	local m: TextDepthMode = mode or "DarkDrop"
	local stroke = label:FindFirstChild("OpticalTextDepth") :: UIStroke?
	if not stroke then
		stroke = Instance.new("UIStroke")
		stroke.Name = "OpticalTextDepth"
		stroke.ApplyStrokeMode = Enum.ApplyStrokeMode.Contextual
		stroke.LineJoinMode = Enum.LineJoinMode.Round
		stroke.Parent = label
	end
	if m == "DarkDrop" then
		stroke.Color = Color3.fromRGB(6, 22, 68)
		stroke.Thickness = 1.4
		stroke.Transparency = 0.56
	elseif m == "LightEtch" then
		stroke.Color = Color3.fromRGB(255, 255, 255)
		stroke.Thickness = 1.2
		stroke.Transparency = 0.42
	else
		stroke.Color = ColorTokens.EnergyCyan
		stroke.Thickness = 1.3
		stroke.Transparency = 0.52
	end
end

return Typography
