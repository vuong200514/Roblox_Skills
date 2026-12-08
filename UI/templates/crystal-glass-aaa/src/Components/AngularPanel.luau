--!strict
-- AAA Crystal-Glass UI Component — Asymmetric Translucent Chassis + 4x SSAA Retina Corners.
-- Reference virtual resolution: 1180x680 (auto-scaled via UIScale to fit phones -> 1440p).
-- Includes reusable `AngularPanel.attachRetinaCorners(parent, zIndex)` for secondary modals
-- (`Lobby`, `Stats`, `Clash`, `Admin`) and `AngularPanel.createPixelLockedShowcaseFrame()` pattern.

local TweenService = game:GetService("TweenService")

local AssetRegistry = require(script.Parent.Parent.DesignSystem.AssetRegistry)
local ColorTokens = require(script.Parent.Parent.DesignSystem.ColorTokens)
local MotionTokens = require(script.Parent.Parent.DesignSystem.MotionTokens)
local Typography = require(script.Parent.Parent.DesignSystem.Typography)

export type AngularPanelOptions = {
	name: string,
	pageTitle: string,
	bgTheme: string?,
	showCurrency: boolean?,
	onClose: (() -> ())?,
}

export type AngularPanelHandle = {
	panel: CanvasGroup,
	contentRoot: Frame,
	setCurrency: (amount: number) -> (),
	setVisible: (visible: boolean) -> (),
	destroy: () -> (),
}

local REF_WIDTH = 1180
local REF_HEIGHT = 680

local AngularPanel = {}

-- Mounts the 4 dedicated 512px 4x SSAA Retina corners locked 1:1 to `asymmetric_chassis_polygon`.
-- Call this on ANY secondary modal Frame (`Lobby`, `Stats`, `Admin`) for 100% unified silhouette sharpness!
function AngularPanel.attachRetinaCorners(parent: Instance, zIndex: number)
	local defs = {
		{ name = "CornerTL", img = AssetRegistry.Corners.TL, pos = UDim2.fromScale(0, 0), sz = UDim2.fromScale(0.30, 0.30) },
		{ name = "CornerTR", img = AssetRegistry.Corners.TR, pos = UDim2.fromScale(0.70, 0), sz = UDim2.fromScale(0.30, 0.30) },
		{ name = "CornerBL", img = AssetRegistry.Corners.BL, pos = UDim2.fromScale(0, 0.70), sz = UDim2.fromScale(0.322, 0.30) },
		{ name = "CornerBR", img = AssetRegistry.Corners.BR, pos = UDim2.fromScale(0.678, 0.70), sz = UDim2.fromScale(0.322, 0.30) },
	}
	for _, d in defs do
		local c = Instance.new("ImageLabel")
		c.Name = d.name
		c.Position = d.pos
		c.Size = d.sz
		c.BackgroundTransparency = 1
		c.BorderSizePixel = 0
		c.Image = d.img
		c.ScaleType = Enum.ScaleType.Stretch
		c.ZIndex = zIndex
		c.Parent = parent
	end
end

-- Demonstrates the Pixel-Locked 1:1 Chamfer Masking pattern (ZERO dark square corner bleed!).
-- Mount both `StageBg` and `FrameOverlay` directly at Scale(1,1) on `root`; keep `stageClip`
-- 100% transparent (`BackgroundTransparency = 1`) and safely inset (`0.052, 0.044`).
function AngularPanel.createPixelLockedShowcaseShell(parent: Instance): (Frame, Frame)
	local root = Instance.new("Frame")
	root.Name = "PixelLockedShowcase"
	root.BackgroundTransparency = 1
	root.BorderSizePixel = 0
	root.ClipsDescendants = false
	root.Parent = parent

	local bg = Instance.new("ImageLabel")
	bg.Name = "StageBg"
	bg.Size = UDim2.fromScale(1, 1)
	bg.BackgroundTransparency = 1
	bg.BorderSizePixel = 0
	bg.Image = AssetRegistry.Showcase.StageBg
	bg.ScaleType = Enum.ScaleType.Stretch
	bg.ZIndex = 1
	bg.Parent = root

	local stageClip = Instance.new("Frame")
	stageClip.Name = "StageClip"
	stageClip.Position = UDim2.fromScale(0.052, 0.044)
	stageClip.Size = UDim2.fromScale(0.896, 0.912)
	stageClip.BackgroundTransparency = 1
	stageClip.BorderSizePixel = 0
	stageClip.ClipsDescendants = true
	stageClip.ZIndex = 2
	stageClip.Parent = root

	local frameOverlay = Instance.new("ImageLabel")
	frameOverlay.Name = "FrameOverlay"
	frameOverlay.Size = UDim2.fromScale(1, 1)
	frameOverlay.BackgroundTransparency = 1
	frameOverlay.BorderSizePixel = 0
	frameOverlay.Image = AssetRegistry.Showcase.FrameOverlay
	frameOverlay.ScaleType = Enum.ScaleType.Stretch
	frameOverlay.ZIndex = 20
	frameOverlay.Parent = root

	return root, stageClip
end

local function formatNumber(n: number): string
	local s = tostring(math.floor(n))
	local k = 1
	while k > 0 do
		s, k = string.gsub(s, "^(-?%d+)(%d%d%d)", "%1,%2")
	end
	return s
end

function AngularPanel.create(parent: Instance, opts: AngularPanelOptions): AngularPanelHandle
	local panel = Instance.new("CanvasGroup")
	panel.Name = opts.name
	panel.AnchorPoint = Vector2.new(0.5, 0.5)
	panel.Position = UDim2.new(0.5, 0, 0.5, -14) -- Clears bottom floating wing dock
	panel.Size = UDim2.fromOffset(REF_WIDTH, REF_HEIGHT)
	panel.BackgroundTransparency = 1
	panel.BorderSizePixel = 0
	panel.ClipsDescendants = false
	panel.Visible = false
	panel.ZIndex = 10
	panel.Parent = parent

	local uiScale = Instance.new("UIScale")
	uiScale.Scale = 1
	uiScale.Parent = panel

	local function updateScale()
		local cam = workspace.CurrentCamera
		if not cam then
			return
		end
		local vp = cam.ViewportSize
		if vp.X <= 0 or vp.Y <= 0 then
			return
		end
		local sc = math.min((vp.X * 0.94) / REF_WIDTH, ((vp.Y - 46) * 0.93) / REF_HEIGHT)
		uiScale.Scale = math.clamp(sc, 0.42, 1.45)
	end

	local camConn: RBXScriptConnection? = nil
	local function hookCamera()
		if camConn then
			camConn:Disconnect()
			camConn = nil
		end
		local cam = workspace.CurrentCamera
		if cam then
			camConn = cam:GetPropertyChangedSignal("ViewportSize"):Connect(updateScale)
			updateScale()
		end
	end
	local worldCamConn = workspace:GetPropertyChangedSignal("CurrentCamera"):Connect(hookCamera)
	hookCamera()

	-- LAYER 1: Bespoke Real-Artwork Optically Translucent Frosted Crystal Shell
	local shellBase = Instance.new("ImageLabel")
	shellBase.Name = "ShellBase"
	shellBase.Size = UDim2.fromScale(1, 1)
	shellBase.BackgroundTransparency = 1
	shellBase.BorderSizePixel = 0
	shellBase.Image = AssetRegistry.panelBackground(opts.bgTheme or opts.pageTitle)
	shellBase.ScaleType = Enum.ScaleType.Stretch
	shellBase.ZIndex = 1
	shellBase.Parent = panel

	-- LAYER 2: Whisper-Subtle Geometric Tiled Pattern (lets real artwork breathe!)
	if AssetRegistry.Shell.PatternTile ~= "rbxassetid://0" then
		local patTile = Instance.new("ImageLabel")
		patTile.Name = "PatternTile"
		patTile.Position = UDim2.fromOffset(26, 52)
		patTile.Size = UDim2.new(1, -52, 1, -94)
		patTile.BackgroundTransparency = 1
		patTile.BorderSizePixel = 0
		patTile.Image = AssetRegistry.Shell.PatternTile
		patTile.ImageColor3 = ColorTokens.ElectricBlue
		patTile.ImageTransparency = 0.94
		patTile.ScaleType = Enum.ScaleType.Tile
		patTile.TileSize = UDim2.fromOffset(180, 180)
		patTile.ZIndex = 2
		patTile.Parent = panel
	end

	-- LAYER 3: 4 Dedicated High-DPI 4x SSAA Retina Corners
	AngularPanel.attachRetinaCorners(panel, 4)

	-- Top-Left Header Wing
	local headerWing = Instance.new("ImageLabel")
	headerWing.Name = "HeaderWing"
	headerWing.Position = UDim2.fromOffset(22, 10)
	headerWing.Size = UDim2.fromOffset(446, 62)
	headerWing.BackgroundTransparency = 1
	headerWing.BorderSizePixel = 0
	headerWing.Image = AssetRegistry.Shell.HeaderWingBg
	headerWing.ScaleType = Enum.ScaleType.Stretch
	headerWing.ZIndex = 12
	headerWing.Parent = panel

	local titleLbl = Instance.new("TextLabel")
	titleLbl.Name = "PageTitle"
	titleLbl.Position = UDim2.fromOffset(232, 0)
	titleLbl.Size = UDim2.new(0, 190, 1, 0)
	titleLbl.BackgroundTransparency = 1
	titleLbl.Text = opts.pageTitle
	titleLbl.TextXAlignment = Enum.TextXAlignment.Left
	titleLbl.ZIndex = 14
	Typography.apply(titleLbl, "ScreenTitle", ColorTokens.InkPrimary, 23)
	Typography.applyTextDepth(titleLbl, "LightEtch")
	titleLbl.Parent = headerWing

	-- Top-Right Currency Pill (coin cleanly centered at x=22 to clear slanted left bevel!)
	local currencyLbl: TextLabel? = nil
	if opts.showCurrency ~= false then
		local pill = Instance.new("ImageLabel")
		pill.Name = "CurrencyPill"
		pill.Position = UDim2.new(1, -264, 0, 14)
		pill.Size = UDim2.fromOffset(192, 50)
		pill.BackgroundTransparency = 1
		pill.BorderSizePixel = 0
		pill.Image = AssetRegistry.Shell.CurrencyPill
		pill.ScaleType = Enum.ScaleType.Stretch
		pill.ZIndex = 12
		pill.Parent = panel

		local coin = Instance.new("ImageLabel")
		coin.Name = "CoinIcon"
		coin.AnchorPoint = Vector2.new(0, 0.5)
		coin.Position = UDim2.new(0, 22, 0.5, 0)
		coin.Size = UDim2.fromOffset(30, 30)
		coin.BackgroundTransparency = 1
		coin.Image = AssetRegistry.Icons.CurrencyCoin
		coin.ScaleType = Enum.ScaleType.Fit
		coin.ZIndex = 13
		coin.Parent = pill

		local val = Instance.new("TextLabel")
		val.Name = "CurrencyValue"
		val.AnchorPoint = Vector2.new(1, 0.5)
		val.Position = UDim2.new(1, -24, 0.5, 0)
		val.Size = UDim2.fromOffset(108, 30)
		val.BackgroundTransparency = 1
		val.Text = "0"
		val.TextXAlignment = Enum.TextXAlignment.Right
		val.ZIndex = 13
		Typography.apply(val, "Numeric", ColorTokens.InkPrimary, 20)
		val.FontFace = Typography.Faces.NumericExtra
		Typography.applyTextDepth(val, "LightEtch")
		val.Parent = pill
		currencyLbl = val
	end

	-- Top-Right Crystal Close Hex
	local closeBtn = Instance.new("ImageButton")
	closeBtn.Name = "CloseHexBtn"
	closeBtn.Position = UDim2.new(1, -68, 0, 12)
	closeBtn.Size = UDim2.fromOffset(54, 54)
	closeBtn.BackgroundTransparency = 1
	closeBtn.AutoButtonColor = false
	closeBtn.Image = AssetRegistry.Shell.CloseHex
	closeBtn.ScaleType = Enum.ScaleType.Fit
	closeBtn.Selectable = true
	closeBtn.ZIndex = 15
	closeBtn.Parent = panel

	local closeIcon = Instance.new("ImageLabel")
	closeIcon.Name = "CloseX"
	closeIcon.AnchorPoint = Vector2.new(0.5, 0.5)
	closeIcon.Position = UDim2.fromScale(0.5, 0.5)
	closeIcon.Size = UDim2.fromOffset(20, 20)
	closeIcon.BackgroundTransparency = 1
	closeIcon.Image = AssetRegistry.Icons.CloseX
	closeIcon.ImageColor3 = ColorTokens.InkPrimary
	closeIcon.ScaleType = Enum.ScaleType.Fit
	closeIcon.ZIndex = 16
	closeIcon.Parent = closeBtn

	closeBtn.Activated:Connect(function()
		if opts.onClose then
			opts.onClose()
		end
	end)

	-- Safe Interior Content Container
	local contentRoot = Instance.new("Frame")
	contentRoot.Name = "ContentRoot"
	contentRoot.Position = UDim2.fromOffset(30, 74)
	contentRoot.Size = UDim2.new(1, -60, 1, -110)
	contentRoot.BackgroundTransparency = 1
	contentRoot.BorderSizePixel = 0
	contentRoot.ZIndex = 10
	contentRoot.Parent = panel

	local isShown = false
	local function setVisible(visible: boolean)
		if visible == isShown then
			return
		end
		isShown = visible
		if visible then
			panel.Visible = true
			if MotionTokens.isReducedMotion() then
				panel.GroupTransparency = 0
				panel.Position = UDim2.new(0.5, 0, 0.5, -14)
			else
				panel.GroupTransparency = 1
				panel.Position = UDim2.new(0.5, 0, 0.5, 10)
				TweenService:Create(panel, MotionTokens.Info.Open, {
					GroupTransparency = 0,
					Position = UDim2.new(0.5, 0, 0.5, -14),
				}):Play()
			end
		else
			if MotionTokens.isReducedMotion() then
				panel.GroupTransparency = 1
				panel.Visible = false
			else
				local tw = TweenService:Create(panel, MotionTokens.Info.Close, {
					GroupTransparency = 1,
					Position = UDim2.new(0.5, 0, 0.5, 4),
				})
				tw.Completed:Connect(function()
					if not isShown then
						panel.Visible = false
					end
				end)
				tw:Play()
			end
		end
	end

	return {
		panel = panel,
		contentRoot = contentRoot,
		setCurrency = function(amount: number)
			if currencyLbl then
				currencyLbl.Text = formatNumber(amount)
			end
		end,
		setVisible = setVisible,
		destroy = function()
			if camConn then
				camConn:Disconnect()
			end
			worldCamConn:Disconnect()
			panel:Destroy()
		end,
	}
end

return AngularPanel
