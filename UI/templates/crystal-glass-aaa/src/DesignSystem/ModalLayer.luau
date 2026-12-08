--!strict
-- AAA Crystal-Glass UI Design System — Central Modal Layer & HUD Occlusion Manager.
-- Prevents gameplay/debug ScreenGuis from bleeding through translucent full-screen menus,
-- restores each HUD's exact prior Enabled state on close, and drives the optical translucent
-- ModalAmbient bokeh backdrop + Lighting.BlurEffect.

local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")

local AssetRegistry = require(script.Parent.AssetRegistry)
local MotionTokens = require(script.Parent.MotionTokens)

local ModalLayer = {}

-- ScreenGuis that remain visible while a full-screen modal is open (modals themselves + bottom dock + toasts).
local PROTECTED_GUIS: { [string]: boolean } = {
	ModalBackdropGui = true,
	BottomNavDock = true,
	InventoryModalGui = true,
	ShopModalGui = true,
	SettingsModalGui = true,
	LobbyModalGui = true,
}

local activeModals: { [string]: boolean } = {}
local savedEnabled: { [ScreenGui]: boolean } = {}
local isSuppressed = false
local backdropActive = false

local backdropGui: ScreenGui? = nil
local backdropVeil: Frame? = nil
local backdropArt: ImageLabel? = nil
local blurEffect: BlurEffect? = nil

function ModalLayer.registerProtectedGui(guiName: string)
	PROTECTED_GUIS[guiName] = true
end

local function ensureBlur(): BlurEffect
	if blurEffect and blurEffect.Parent then
		return blurEffect
	end
	local existing = Lighting:FindFirstChild("CrystalModalBlur")
	local blur = if existing and existing:IsA("BlurEffect") then existing else Instance.new("BlurEffect")
	blur.Name = "CrystalModalBlur"
	blur.Size = 0
	blur.Enabled = false
	blur.Parent = Lighting
	blurEffect = blur
	return blur
end

local function ensureBackdrop(): (ScreenGui, Frame, ImageLabel)
	if backdropGui and backdropGui.Parent and backdropVeil and backdropArt then
		return backdropGui, backdropVeil, backdropArt
	end
	local pg = Players.LocalPlayer:WaitForChild("PlayerGui")
	local gui = Instance.new("ScreenGui")
	gui.Name = "ModalBackdropGui"
	gui.ResetOnSpawn = false
	gui.IgnoreGuiInset = true
	gui.DisplayOrder = 22
	gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
	gui.Enabled = false
	gui.Parent = pg

	-- Soft cobalt optical glaze letting blurred live 3D Roblox world breathe underneath
	local veil = Instance.new("Frame")
	veil.Name = "OpticalVeil"
	veil.Size = UDim2.fromScale(1, 1)
	veil.BackgroundColor3 = Color3.fromRGB(8, 32, 92)
	veil.BackgroundTransparency = 1
	veil.BorderSizePixel = 0
	veil.ZIndex = 1
	veil.Parent = gui

	-- Radial translucent real-artwork ambient bokeh backdrop (alpha ~56% center -> ~86% edges)
	local art = Instance.new("ImageLabel")
	art.Name = "AmbientBokehArt"
	art.Size = UDim2.fromScale(1, 1)
	art.BackgroundTransparency = 1
	art.BorderSizePixel = 0
	art.Image = AssetRegistry.Backgrounds.ModalAmbient
	art.ScaleType = Enum.ScaleType.Crop
	art.ImageTransparency = 1
	art.ZIndex = 2
	art.Parent = gui

	backdropGui, backdropVeil, backdropArt = gui, veil, art
	return gui, veil, art
end

local function applyHudSuppression(suppress: boolean)
	if suppress == isSuppressed then
		return
	end
	isSuppressed = suppress
	local pg = Players.LocalPlayer:FindFirstChildOfClass("PlayerGui")
	if not pg then
		return
	end

	if suppress then
		table.clear(savedEnabled)
		for _, child in pg:GetChildren() do
			if child:IsA("ScreenGui") and not PROTECTED_GUIS[child.Name] and child.DisplayOrder <= 45 then
				savedEnabled[child] = child.Enabled
				child.Enabled = false
			end
		end
	else
		for sg, wasEnabled in savedEnabled do
			if sg and sg.Parent then
				sg.Enabled = wasEnabled
			end
		end
		table.clear(savedEnabled)
	end
end

local function setBackdropVisible(visible: boolean)
	if visible == backdropActive then
		return
	end
	backdropActive = visible
	local gui, veil, art = ensureBackdrop()
	local blur = ensureBlur()

	if visible then
		gui.Enabled = true
		blur.Enabled = true
		if MotionTokens.isReducedMotion() then
			blur.Size = 12
			veil.BackgroundTransparency = 0.78
			art.ImageTransparency = 0.18
		else
			TweenService:Create(blur, MotionTokens.Info.Open, { Size = 14 }):Play()
			TweenService:Create(veil, MotionTokens.Info.Open, { BackgroundTransparency = 0.78 }):Play()
			TweenService:Create(art, MotionTokens.Info.Open, { ImageTransparency = 0.18 }):Play()
		end
	else
		if MotionTokens.isReducedMotion() then
			blur.Size = 0
			blur.Enabled = false
			veil.BackgroundTransparency = 1
			art.ImageTransparency = 1
			gui.Enabled = false
		else
			TweenService:Create(blur, MotionTokens.Info.Close, { Size = 0 }):Play()
			TweenService:Create(veil, MotionTokens.Info.Close, { BackgroundTransparency = 1 }):Play()
			local tw = TweenService:Create(art, MotionTokens.Info.Close, { ImageTransparency = 1 })
			tw.Completed:Connect(function()
				if not backdropActive then
					gui.Enabled = false
					blur.Enabled = false
				end
			end)
			tw:Play()
		end
	end
end

function ModalLayer.setOpen(modalId: string, open: boolean)
	if open then
		activeModals[modalId] = true
	else
		activeModals[modalId] = nil
	end
	local anyOpen = next(activeModals) ~= nil
	applyHudSuppression(anyOpen)
	setBackdropVisible(anyOpen)
end

function ModalLayer.isAnyOpen(): boolean
	return next(activeModals) ~= nil
end

return ModalLayer
