# 01 — Physical PBR Calibration & Material Values Manual

> **Golden Rule:** Even in stylized / high-fantasy worlds, **physically calibrated PBR values** prevent dark crushed black models, blown-out blinding white bloom, and greasy fake-plastic reflections under real-time lighting.

---

## 1. Albedo (Base Color) Luminance Bounds
| Surface Type | Valid sRGB Range | Reference Examples |
| :--- | :---: | :--- |
| **Dark Dielectrics** (basalt, charcoal, dark rubber, wet bark) | **`30–65`** | Basalt `(44, 46, 52)` — NEVER `(0, 0, 0)` (kills bounce light and AO!) |
| **Mid Dielectrics** (stone, wood, brick, leather, coral, cloth) | **`75–185`** | Limestone `(172, 166, 152)`, Oak `(126, 94, 66)`, Turf `(68, 128, 62)` |
| **Bright Dielectrics** (white marble, snow, bone, white paint) | **`195–240`** | Marble `(226, 224, 218)`, Snow `(234, 238, 244)` — NEVER `(255, 255, 255)`! |
| **Bare Metals (`F0` Reflectance)** | **`>= 180`** | Gold `(255, 226, 155)`, Bronze `(244, 228, 173)`, Copper `(250, 208, 192)`, Iron/Steel `(196, 199, 199)` |

> **Why Dark Metals Are Wrong:** A bare metal cannot have sRGB `< 150`. If iron looks dark brown/black, that layer is **oxide/rust/paint/soot** — which is a **dielectric (`Metallic = 0.0`)**, NOT metallic!

---

## 2. Binary Metallic & Stylized Gold Calibration
1. **Binary Metallic Rule:** Set `Metallic = 0.0` on dielectrics and `Metallic = 1.0` on clean bare metals. Mid-values (`0.15–0.85`) belong ONLY in anti-aliased transition edges between rust/paint and exposed metal.
2. **Roblox Cartoon / Stylized Gold Sky-Reflection Trap:**
   - Under bright blue outdoor Roblox skyboxes, `Metallic = 1.0` + `Roughness = 0.2` gold reflects the blue sky and shifts toward **muddy olive-green**!
   - **Fix:** For vibrant stylized gold/brass trim, either keep **`Metallic ≈ 0.15–0.35`** with rich golden albedo OR increase `Lighting.EnvironmentSpecularScale` with warm sky reflections!

---

## 3. Roughness Breakup (Eliminating Uniform Plastic)
Never ship a flat single-number `Roughness = 0.5` across an entire prop! Real surfaces tell a story through **roughness contrast (`std >= 0.02–0.03`)**:
- **Polished / Worn Convex Edges:** `Roughness = 0.18–0.34` (catch bright specular rim highlights)
- **General Surface Body:** `Roughness = 0.42–0.65` (multi-scale noise breakup `±0.10`)
- **Dusty / Mossy / Grimy Concave Crevices:** `Roughness = 0.72–0.92` (matte light absorption)
- **Wet / Slick Surfaces (ice, rain, wet stone):** `Roughness = 0.08–0.24`

---

## 4. Stylized High-Craft PBR/NPR Blend (Roblox-Safe)
Bake subtle stylized appeal directly into `BaseColor` (`15–25%` strength) while keeping real-time PBR normal/roughness lighting alive:
- **Vertical Value Gradient:** Ground the base slightly darker (`0.78×` luminance) rising smoothly to a vibrant sunlit crown (`1.12×`).
- **Warm/Cool AO Tinting:** Tint concave AO crevices with cool deep shadows (or warm volcanic ember tones) instead of dull muddy gray!
- **Crisp Convex Edge Highlights:** Lift exposed bevel ridges slightly (`+8–15%` value) via baked `Curvature` so silhouettes read instantly at gameplay distance.

---

## 5. Critical Roblox Material Traps
1. **`MeshPart.TextureID` Disables `MaterialVariant`:** If you want Roblox Studs (`ClassicStuddedHide`) or a `MaterialVariant` surface pattern, keep `TextureID = ""` and separate untextured color zones per `MeshPart`.
2. **Warm Glow = Real `Neon` Sub-Mesh (Not Emissive Map):** Warm emissive textures drift toward pale yellow-white; reserve real `Neon` sub-meshes (`<= 10–15%` of total surface area) for crisp runes, cores, visors, and eyes.
3. **Opaque Eye / Face Plates:** Roblox renders transparent pixels on `MeshPart.TextureID` as **solid black**! Always upload eye/face textures 100% opaque, and give important faces dedicated UV area or their own sub-part so they stay razor-sharp.
4. **Smooth Color Boundaries:** Never assign colors by jagged face-level rules — paint smooth surface fields or cut clean border loops so markings never look sawtoothed!
