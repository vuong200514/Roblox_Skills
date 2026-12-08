--!strict
-- AAA Crystal-Glass UI Design System — Color Tokens (60 / 25 / 10 / 5 Ratio).
-- Customize palette anchors per game genre while preserving contrast & semantic roles.

export type RarityId = "Common" | "Uncommon" | "Rare" | "Epic" | "Legendary" | "Mythic"

export type RarityToken = {
	fill: Color3,
	text: Color3,
	stroke: Color3,
	ring: Color3,
	wingKey: string,
	shimmer: boolean,
}

local ColorTokens = {}

-- 60% Bright Frosted Surfaces (swap to dark slate glass for Dark Tactical themes)
ColorTokens.IceWhite = Color3.fromRGB(245, 249, 255)
ColorTokens.CoolWhite = Color3.fromRGB(223, 235, 250)
ColorTokens.CeramicTop = Color3.fromRGB(252, 254, 255)
ColorTokens.CeramicBottom = Color3.fromRGB(233, 243, 254)

-- 25% Deep Brand Structure
ColorTokens.DeepNavy = Color3.fromRGB(16, 37, 78)
ColorTokens.MidnightStage = Color3.fromRGB(7, 24, 68)
ColorTokens.ElectricBlue = Color3.fromRGB(20, 89, 245)
ColorTokens.CobaltDeep = Color3.fromRGB(8, 60, 210)
ColorTokens.CobaltBright = Color3.fromRGB(16, 128, 255)

-- 10% Energy Accents
ColorTokens.EnergyCyan = Color3.fromRGB(25, 205, 239)
ColorTokens.CyanIce = Color3.fromRGB(132, 238, 255)

-- 5% High-Value Focal Accents
ColorTokens.BlazeOrange = Color3.fromRGB(255, 99, 33)
ColorTokens.SportGold = Color3.fromRGB(255, 200, 61)
ColorTokens.GoldLight = Color3.fromRGB(255, 238, 126)
ColorTokens.SuccessGreen = Color3.fromRGB(18, 184, 120)
ColorTokens.EmeraldBright = Color3.fromRGB(22, 218, 126)
ColorTokens.MutedSteel = Color3.fromRGB(132, 152, 180)

-- Text Ink Hierarchy
ColorTokens.InkPrimary = Color3.fromRGB(16, 37, 78)
ColorTokens.InkSecondary = Color3.fromRGB(74, 102, 148)
ColorTokens.InkMuted = Color3.fromRGB(122, 146, 178)
ColorTokens.InkInverse = Color3.fromRGB(255, 255, 255)
ColorTokens.InkInverseSoft = Color3.fromRGB(186, 224, 255)

-- Unified Rarity Tokens (purely visual — never couples to gameplay balance)
ColorTokens.Rarity = table.freeze({
	Common = table.freeze({
		fill = Color3.fromRGB(214, 232, 246),
		text = Color3.fromRGB(36, 78, 118),
		stroke = Color3.fromRGB(154, 196, 226),
		ring = Color3.fromRGB(34, 220, 192),
		wingKey = "steel",
		shimmer = false,
	}),
	Uncommon = table.freeze({
		fill = Color3.fromRGB(198, 246, 222),
		text = Color3.fromRGB(12, 118, 72),
		stroke = Color3.fromRGB(64, 214, 148),
		ring = Color3.fromRGB(22, 224, 148),
		wingKey = "emerald",
		shimmer = false,
	}),
	Rare = table.freeze({
		fill = Color3.fromRGB(186, 232, 255),
		text = Color3.fromRGB(14, 72, 168),
		stroke = Color3.fromRGB(78, 178, 252),
		ring = Color3.fromRGB(28, 178, 255),
		wingKey = "volt",
		shimmer = false,
	}),
	Epic = table.freeze({
		fill = Color3.fromRGB(224, 206, 255),
		text = Color3.fromRGB(98, 36, 196),
		stroke = Color3.fromRGB(168, 118, 252),
		ring = Color3.fromRGB(178, 92, 255),
		wingKey = "phantom",
		shimmer = false,
	}),
	Legendary = table.freeze({
		fill = Color3.fromRGB(255, 232, 174),
		text = Color3.fromRGB(164, 82, 6),
		stroke = Color3.fromRGB(255, 184, 48),
		ring = Color3.fromRGB(255, 168, 28),
		wingKey = "amber",
		shimmer = true,
	}),
	Mythic = table.freeze({
		fill = Color3.fromRGB(255, 236, 152),
		text = Color3.fromRGB(158, 38, 74),
		stroke = Color3.fromRGB(255, 108, 148),
		ring = Color3.fromRGB(214, 74, 255),
		wingKey = "phantom",
		shimmer = true,
	}),
}) :: { [string]: RarityToken }

function ColorTokens.getRarity(id: string?): RarityToken
	if id and ColorTokens.Rarity[id] then
		return ColorTokens.Rarity[id]
	end
	return ColorTokens.Rarity.Common
end

return ColorTokens
