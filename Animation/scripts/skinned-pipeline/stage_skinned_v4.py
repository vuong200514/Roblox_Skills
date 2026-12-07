#!/usr/bin/env python3
"""Shark Empire V4 — Upload & Stage Smooth-Skinned Blender Models + ClipsV3 into Live Studio.

Uploads `studio/<Key>.glb` via Roblox Open Cloud, stages the skinned Model into
`ReplicatedStorage.Shared.Assets.SharkEmpireSkinnedModels/<Key>` (applying ClassicStuddedHide,
Neon, SmoothPlastic, exact colors, and SkinAnchor Motor6Ds), and installs the 8-clip
base64 buffer into `SharkEmpireSkinnedModels/ClipsV3/<Key>`.

Usage:
    set PROJECT_ROOT=/path/to/your/roblox-project
    python scripts/skinned-pipeline/stage_skinned_v4.py ModelKey1 ModelKey2
"""
from __future__ import annotations

import base64
import json
import os
import pathlib
import struct
import sys
import time

ROOT = pathlib.Path(os.environ.get("PROJECT_ROOT", ".")).resolve()
if (ROOT / "scripts").exists():
    sys.path.insert(0, str(ROOT / "scripts"))
try:
    from upload_creatures_to_cloud import CREATOR_USER_ID, McpClient, parse_cloud_json  # type: ignore # noqa: E402
    from upload_and_swap_creatures import resolve_live_studio_id  # type: ignore # noqa: E402
except ImportError:
    CREATOR_USER_ID = os.environ.get("ROBLOX_CREATOR_USER_ID", "")
    McpClient = None  # Provide your project's Studio MCP / Open Cloud client wrapper
    parse_cloud_json = None
    resolve_live_studio_id = None

BUILD_DIR = pathlib.Path(
    os.environ.get(
        "ANIM_BUILD_DIR",
        str(ROOT / "assets" / "inbox" / "_upgrade_reviews" / "_animation_rebuild"),
    )
).resolve()
STUDIO_DIR = pathlib.Path(
    os.environ.get("ANIM_STUDIO_DIR", str(BUILD_DIR / "studio"))
).resolve()
IDS_PATH = STUDIO_DIR / "asset_ids_v4.json"


def payload_luau(value) -> str:
    return f"game:GetService('HttpService'):JSONDecode({json.dumps(json.dumps(value, separators=(',', ':')))})"


def linear_to_srgb_byte(val: float) -> int:
    v = max(0.0, min(1.0, val))
    s = 12.92 * v if v <= 0.0031308 else 1.055 * (v ** (1.0 / 2.4)) - 0.055
    return round(max(0.0, min(1.0, s)) * 255)


def _read_accessor_vals(gltf: dict, bin_chunk: bytes, acc_idx: int) -> list:
    acc = gltf["accessors"][acc_idx]
    bv = gltf["bufferViews"][acc["bufferView"]]
    offset = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
    count = acc["count"]
    ctype = acc["componentType"]
    atype = acc["type"]
    ncomp = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[atype]
    fmt_ch, csize = {5121: ("B", 1), 5123: ("H", 2), 5125: ("I", 4), 5126: ("f", 4)}[ctype]
    stride = bv.get("byteStride", ncomp * csize)
    fmt = f"<{ncomp}{fmt_ch}"
    vals = []
    for i in range(count):
        v = struct.unpack_from(fmt, bin_chunk, offset + i * stride)
        vals.append(v[0] if ncomp == 1 else v)
    return vals


def extract_glb_materials(glb_path: pathlib.Path) -> list[dict]:
    raw = glb_path.read_bytes()
    ln = struct.unpack_from("<I", raw, 12)[0]
    gltf = json.loads(raw[20 : 20 + ln])
    bin_start = 20 + ln + 8
    bin_chunk = raw[bin_start:] if len(raw) > bin_start else b""
    pos_cache: dict[int, list] = {}
    out = []
    for mesh in gltf.get("meshes", []):
        m_title = mesh.get("name", "")
        for prim in mesh.get("primitives", []):
            p_idx = prim["attributes"]["POSITION"]
            pos_acc = gltf["accessors"][p_idx]
            lo, hi = list(pos_acc["min"]), list(pos_acc["max"])
            if bin_chunk and "indices" in prim:
                if p_idx not in pos_cache:
                    pos_cache[p_idx] = _read_accessor_vals(gltf, bin_chunk, p_idx)
                verts = pos_cache[p_idx]
                idxs = _read_accessor_vals(gltf, bin_chunk, prim["indices"])
                used = {vi for vi in idxs if 0 <= vi < len(verts)}
                if used:
                    xs = [verts[vi][0] for vi in used]
                    ys = [verts[vi][1] for vi in used]
                    zs = [verts[vi][2] for vi in used]
                    lo = [min(xs), min(ys), min(zs)]
                    hi = [max(xs), max(ys), max(zs)]
            mat = gltf["materials"][prim["material"]]
            mname = mat.get("name", "SE_Default__smooth")
            col = mat.get("pbrMetallicRoughness", {}).get("baseColorFactor", [1, 1, 1])[:3]
            is_neon = mname.endswith("__neon") or any(v > 0.05 for v in mat.get("emissiveFactor", []))
            is_stud = mname.endswith("__stud") or ("normalTexture" in mat)
            out.append({
                "mesh_name": m_title,
                "name": mname,
                "color": [linear_to_srgb_byte(c) for c in col],
                "emissive": is_neon,
                "stud": is_stud and not is_neon,
                "center": [round((a + b) * 0.5, 5) for a, b in zip(lo, hi)],
                "size": [round(b - a, 5) for a, b in zip(lo, hi)],
            })
    return out


def pack_clips_luau(poses: dict, joints: dict) -> str:
    lines = ["-- Generated from authored Blender V4 smooth-skinned actions.", "return {"]
    for name, clip in poses.items():
        jnames = clip["joints"]
        frames = clip["frames"]
        samples = []
        # Preserve 100% lossless 30-FPS frames on combat clips so rapid jaw/pincer snaps never blur!
        if name in ("BiteAttack", "AttackCombo2", "AttackCombo3", "RangedFire", "SkillCast"):
            count = max(2, len(frames))
        else:
            count = max(2, (len(frames) - 1 + 1) // 2 + 1)
        for idx in range(count):
            frame = frames[round(idx * (len(frames) - 1) / (count - 1))]
            for j, jname in enumerate(jnames):
                px, py, pz, qx, qy, qz, qw = frame[j * 7 : j * 7 + 7]
                x, y, z = joints[jname]["pivot"]
                tx = 2.0 * (qy * z - qz * y)
                ty = 2.0 * (qz * x - qx * z)
                tz = 2.0 * (qx * y - qy * x)
                pos = (
                    px + qw * tx + qy * tz - qz * ty,
                    py + qw * ty + qz * tx - qx * tz,
                    pz + qw * tz + qx * ty - qy * tx,
                )
                packed = [max(-32767, min(32767, round(p * 8192))) for p in pos] + [
                    max(-32767, min(32767, round(q * 32767))) for q in (qx, qy, qz, qw)
                ]
                samples.append(struct.pack("<7h", *packed))
        b64 = base64.b64encode(b"".join(samples)).decode("ascii")
        names_lit = "{" + ", ".join(json.dumps(n) for n in jnames) + "}"
        secs = (len(frames) - 1) / 30.0
        lines.append(f'    {name} = {{ {names_lit}, "{b64}", {count}, {secs:.6f} }},')
    lines.append("}")
    return "\n".join(lines)


STAGE_LUAU = r"""
local RS = game:GetService("ReplicatedStorage")
local MaterialService = game:GetService("MaterialService")
local InsertService = game:GetService("InsertService")
local Shared = RS.Shared
local StudGen = require(Shared.Visuals.StudMaterialGenerator)
pcall(function() StudGen.EnsureClassicStuddedHide() end)
local hasStud = MaterialService:FindFirstChild("ClassicStuddedHide") ~= nil

local folder = Shared.Assets:FindFirstChild("SharkEmpireSkinnedModels")
assert(folder, "Missing SharkEmpireSkinnedModels")

local oldModel = folder:FindFirstChild(key)
if oldModel then oldModel:Destroy() end

local loaded = InsertService:LoadAsset(assetId)
local imported = assert(loaded:FindFirstChildWhichIsA("Model"), "No Model in asset " .. key)
for _, d in ipairs(imported:GetDescendants()) do
    if d:IsA("PackageLink") then d:Destroy() end
end

local oldRoot = assert(imported:FindFirstChild("RootPart", true), "No RootPart in " .. key)
assert(oldRoot:IsA("BasePart"), "RootPart not BasePart")
local facing = CFrame.Angles(0, math.pi, 0)
imported:PivotTo(facing * oldRoot.CFrame:Inverse() * imported:GetPivot())

local model = Instance.new("Model")
model.Name = key
model.LevelOfDetail = Enum.ModelLevelOfDetail.Disabled
model.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
model:SetAttribute("SkinMeshKey", key)
model:SetAttribute("SkinAssetId", tostring(assetId))

local root = Instance.new("Part")
root.Name = "RootPart"
root.Size = Vector3.new(2, 2, 4)
root.Anchored = true
root.Transparency = 1
root.CanCollide = false
root.CanTouch = false
root.CanQuery = false
root.Parent = model
model.PrimaryPart = root

local body = Instance.new("Model")
body.Name = "BodyMeshGroup"
body.LevelOfDetail = Enum.ModelLevelOfDetail.Disabled
body.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
body.Parent = model
imported.LevelOfDetail = Enum.ModelLevelOfDetail.Disabled
imported.ModelStreamingMode = Enum.ModelStreamingMode.Atomic
imported.Parent = body
oldRoot.Name = "SkinRoot"

local boneByName = {}
local maxDelta = 0
local matched = {}
local meshCount = 0

for _, inst in ipairs(imported:GetDescendants()) do
    if inst:IsA("BasePart") then
        inst.Anchored = false
        inst.Massless = true
        inst.CanCollide = false
        inst.CanTouch = false
        inst.CanQuery = false
    end
    if inst:IsA("Bone") then
        boneByName[inst.Name] = inst
        local exp = joints[inst.Name]
        if exp then
            local p = Vector3.new(exp.pivot[1], exp.pivot[2], exp.pivot[3])
            maxDelta = math.max(maxDelta, (inst.WorldPosition - p).Magnitude)
        end
    elseif inst:IsA("MeshPart") then
        inst.RenderFidelity = Enum.RenderFidelity.Precise
        inst.DoubleSided = true
        local bestScore, bestIdx = math.huge, nil
        for i, mat in ipairs(palette) do
            if matched[i] then continue end
            local sz = Vector3.new(mat.size[1], mat.size[2], mat.size[3])
            local ctr = Vector3.new(mat.center[1], mat.center[2], mat.center[3])
            -- Account for 180-deg Y facing flip on center X/Z + MeshPart bucket prefix bonus!
            local ctrFlip = Vector3.new(-ctr.X, ctr.Y, -ctr.Z)
            local namePenalty = (mat.mesh_name ~= "" and string.find(inst.Name, mat.mesh_name, 1, true) == nil) and 2.5 or 0.0
            local sc1 = (inst.Size - sz).Magnitude + (inst.Position - ctr).Magnitude + namePenalty
            local sc2 = (inst.Size - sz).Magnitude + (inst.Position - ctrFlip).Magnitude + namePenalty
            local sc = math.min(sc1, sc2)
            if sc < bestScore then
                bestScore, bestIdx = sc, i
            end
        end
        if bestIdx then
            matched[bestIdx] = true
            local mat = palette[bestIdx]
            local col = Color3.fromRGB(mat.color[1], mat.color[2], mat.color[3])
            inst.Color = col
            inst:SetAttribute("Zone", mat.name)
            inst:SetAttribute("Studded", mat.stud)
            inst:SetAttribute("Emissive", mat.emissive)
            -- Strip empty SurfaceAppearance & TextureID so ClassicStuddedHide & Neon shine!
            for _, ch in ipairs(inst:GetChildren()) do
                if ch:IsA("SurfaceAppearance") and ch.ColorMap == "" then
                    ch:Destroy()
                end
            end
            pcall(function() inst.TextureID = "" end)
            if mat.emissive then
                inst.Material = Enum.Material.Neon
                pcall(function() inst.MaterialVariant = "" end)
                inst.CastShadow = false
            elseif mat.stud and hasStud then
                inst.Material = Enum.Material.Plastic
                pcall(function() inst.MaterialVariant = "ClassicStuddedHide" end)
                inst.CastShadow = true
            else
                inst.Material = Enum.Material.SmoothPlastic
                pcall(function() inst.MaterialVariant = "" end)
                inst.CastShadow = true
            end
        end
        meshCount += 1
    end
end

local missingBones = {}
local presentCount = 0
for _, _ in pairs(boneByName) do
    presentCount += 1
end
for _, bname in ipairs(requiredBones) do
    if not boneByName[bname] then
        table.insert(missingBones, bname)
    end
end
-- Roblox glTF importer prunes leaf bones with 0 weighted vertices (e.g. PelvicL/R on compact Base stage).
-- Require core Spine_01 + at least half of rig bones to be present!
assert(boneByName["Spine_01"] ~= nil and presentCount >= math.max(4, math.floor(#requiredBones * 0.5)),
    key .. " missing core bones (" .. tostring(presentCount) .. "/" .. tostring(#requiredBones) .. "): " .. table.concat(missingBones, ","))

local weld = Instance.new("WeldConstraint")
weld.Part0 = root
weld.Part1 = oldRoot
weld.Parent = root

-- Build SkinAnchor Motor6Ds for VFX & Combat attachment points!
for _, aname in ipairs({
    "Spine_01", "Spine_02", "Spine_03", "Head", "HeadL", "HeadR", "Jaw",
    "MandibleL", "MandibleR",
    "PectoralFinL", "PectoralFinR", "FlipperFL", "FlipperFR", "FlipperBL", "FlipperBR",
    "ClawOuterL", "ClawOuterR", "ClawInnerL", "ClawInnerR",
    "Tail_01", "Tail_02", "Tail_03",
    "CannonL", "CannonR", "WingMidL", "WingMidR", "Turret"
}) do
    local targetBoneName = aliases[aname] or aname
    local bone = boneByName[targetBoneName]
    if bone then
        local anchor = Instance.new("Part")
        anchor.Name = "SkinAnchor_" .. aname
        anchor.Size = Vector3.new(0.15, 0.15, 0.15)
        anchor.Transparency = 1
        anchor.CanCollide = false
        anchor.CanTouch = false
        anchor.CanQuery = false
        anchor.Anchored = false
        anchor.Massless = true
        anchor.CFrame = CFrame.new(bone.WorldPosition)
        anchor:SetAttribute("JointName", aname)
        anchor.Parent = model
        local m6 = Instance.new("Motor6D")
        m6.Name = aname
        m6.Part0 = root
        m6.Part1 = anchor
        m6.C0 = root.CFrame:ToObjectSpace(anchor.CFrame)
        m6:SetAttribute("SkinAnchor", targetBoneName)
        m6.Parent = root
    end
end

model.Parent = folder
loaded:Destroy()

-- Install ClipsV3 ModuleScript!
local clipsFolder = folder:FindFirstChild("ClipsV3")
if not clipsFolder then
    clipsFolder = Instance.new("Folder")
    clipsFolder.Name = "ClipsV3"
    clipsFolder.Parent = folder
end
local oldClip = clipsFolder:FindFirstChild(key)
if oldClip then oldClip:Destroy() end
local mod = Instance.new("ModuleScript")
mod.Name = key
mod.Parent = clipsFolder
game:GetService("ScriptEditorService"):UpdateSourceAsync(mod, function()
    return clipSource
end)

return string.format("STAGED_V4 %s | meshes=%d/%d | bones=%d | maxBoneDelta=%.4f | clipBytes=%d",
    key, meshCount, #palette, #requiredBones, maxDelta, #clipSource)
"""


def upload_glb_batch(mcp: McpClient, studio_id: str, keys: list[str]) -> dict[str, str]:
    saved_ids = json.loads(IDS_PATH.read_text(encoding="utf-8")) if IDS_PATH.exists() else {}
    new_ids: dict[str, str] = {}
    for start in range(0, len(keys), 4):
        batch = keys[start : start + 4]
        ops: list[tuple[str, str]] = []
        for k in batch:
            glb_path = STUDIO_DIR / f"{k}.glb"
            if not glb_path.exists():
                raise FileNotFoundError(glb_path)
            for attempt in range(4):
                body_obj = {
                    "request": {
                        "assetType": "Model",
                        "displayName": f"SE_SkinV4_{k}"[:48],
                        "description": f"Shark Empire V4 Skinned Rig {k}",
                        "creationContext": {"creator": {"userId": CREATOR_USER_ID}},
                    }
                }
                out = mcp.call_tool(
                    "open_cloud_invoke",
                    {
                        "studio_id": studio_id,
                        "method": "POST",
                        "endpoint": "/assets/v1/assets",
                        "body": json.dumps(body_obj),
                        "files": [{"name": "fileContent", "path": glb_path.as_posix()}],
                        "scopes": ["asset:read", "asset:write"],
                    },
                    timeout=90.0,
                )
                st, data = parse_cloud_json(out)
                if st == 200 and data.get("operationId"):
                    if data.get("done") and data.get("response", {}).get("assetId"):
                        new_ids[k] = str(data["response"]["assetId"])
                    else:
                        ops.append((k, data["operationId"]))
                    print(f"  [UPLOAD_POST] {k} -> op={data.get('operationId')}", flush=True)
                    break
                time.sleep(2.0 * (attempt + 1))
            else:
                raise RuntimeError(f"Failed to upload {k}: {out}")

        for k, op_id in ops:
            for _ in range(45):
                out = mcp.call_tool(
                    "open_cloud_invoke",
                    {
                        "studio_id": studio_id,
                        "method": "GET",
                        "endpoint": f"/assets/v1/operations/{op_id}",
                        "scopes": ["asset:read"],
                    },
                    timeout=45.0,
                )
                st, data = parse_cloud_json(out)
                if st == 200 and data.get("done"):
                    aid = data.get("response", {}).get("assetId")
                    if not aid:
                        # Retry transient Roblox Open Cloud 'Unknown Error' up to 3 times on single file!
                        for retry_idx in range(3):
                            print(f"  [UPLOAD_RETRY {retry_idx + 1}/3] {k} after {data.get('error')}", flush=True)
                            time.sleep(3.0 * (retry_idx + 1))
                            glb_path = STUDIO_DIR / f"{k}.glb"
                            body_obj = {
                                "request": {
                                    "assetType": "Model",
                                    "displayName": f"SE_SkinV4_{k}"[:48],
                                    "description": f"Shark Empire V4 Skinned Rig {k}",
                                    "creationContext": {"creator": {"userId": CREATOR_USER_ID}},
                                }
                            }
                            r_out = mcp.call_tool(
                                "open_cloud_invoke",
                                {
                                    "studio_id": studio_id,
                                    "method": "POST",
                                    "endpoint": "/assets/v1/assets",
                                    "body": json.dumps(body_obj),
                                    "files": [{"name": "fileContent", "path": glb_path.as_posix()}],
                                    "scopes": ["asset:read", "asset:write"],
                                },
                                timeout=90.0,
                            )
                            rst, rdata = parse_cloud_json(r_out)
                            if rst == 200 and rdata.get("operationId"):
                                rop = rdata["operationId"]
                                for _ in range(45):
                                    p_out = mcp.call_tool(
                                        "open_cloud_invoke",
                                        {
                                            "studio_id": studio_id,
                                            "method": "GET",
                                            "endpoint": f"/assets/v1/operations/{rop}",
                                            "scopes": ["asset:read"],
                                        },
                                        timeout=45.0,
                                    )
                                    pst, pdata = parse_cloud_json(p_out)
                                    if pst == 200 and pdata.get("done"):
                                        aid = pdata.get("response", {}).get("assetId")
                                        break
                                    time.sleep(2.0)
                            if aid:
                                break
                        if not aid:
                            raise RuntimeError(f"Upload failed for {k}: {data}")
                    new_ids[k] = str(aid)
                    print(f"  [UPLOAD_OK] {k} -> assetId={aid}", flush=True)
                    break
                time.sleep(2.0)
            else:
                raise TimeoutError(f"Timed out waiting for operation {op_id} ({k})")

    saved_ids.update(new_ids)
    IDS_PATH.write_text(json.dumps(saved_ids, indent=2) + "\n", encoding="utf-8")
    return new_ids


def main():
    keys = [a for a in sys.argv[1:] if not a.startswith("--")]
    reuse_ids = "--reuse-ids" in sys.argv
    clips_only = "--clips-only" in sys.argv
    if not keys:
        print("Usage: stage_skinned_v4.py [--reuse-ids|--clips-only] Key1 Key2 ...")
        return

    mcp = McpClient()
    try:
        try:
            studio_id = resolve_live_studio_id(mcp)
        except RuntimeError:
            studio_id = "14c98028-3e28-405e-86c9-082f7d33651f"
        print(f"Connected to SHARK EMPIRE Edit studio_id={studio_id}", flush=True)
        if clips_only:
            for k in keys:
                meta_path = BUILD_DIR / f"{k}_rig_meta.json"
                if not meta_path.exists():
                    print(f"  [SKIP_NO_META] {k}", flush=True)
                    continue
                meta = json.loads(meta_path.read_text(encoding="utf-8"))
                poses = json.loads((STUDIO_DIR / f"{k}.json").read_text(encoding="utf-8"))
                clip_src = pack_clips_luau(poses, meta["joints"])
                code = (
                    f"local RS = game:GetService('ReplicatedStorage')\n"
                    f"local SES = game:GetService('ScriptEditorService')\n"
                    f"local f = RS.Shared.Assets.SharkEmpireSkinnedModels.ClipsV3\n"
                    f"local old = f:FindFirstChild({json.dumps(k)})\n"
                    f"if old then old:Destroy() end\n"
                    f"local m = Instance.new('ModuleScript')\n"
                    f"m.Name = {json.dumps(k)}\n"
                    f"m.Parent = f\n"
                    f"local src = {json.dumps(clip_src)}\n"
                    f"SES:UpdateSourceAsync(m, function() return src end)\n"
                    f"return 'CLIPS_UPDATED {k} bytes=' .. #src\n"
                )
                res = mcp.call_tool(
                    "execute_luau",
                    {"studio_id": studio_id, "datamodel_type": "Edit", "code": code},
                    timeout=60.0,
                )
                print(" ", res, flush=True)
            return

        if reuse_ids and IDS_PATH.exists():
            asset_ids = json.loads(IDS_PATH.read_text(encoding="utf-8"))
        else:
            asset_ids = upload_glb_batch(mcp, studio_id, keys)

        for k in keys:
            glb_path = STUDIO_DIR / f"{k}.glb"
            meta = json.loads((BUILD_DIR / f"{k}_rig_meta.json").read_text(encoding="utf-8"))
            poses = json.loads((STUDIO_DIR / f"{k}.json").read_text(encoding="utf-8"))
            palette = extract_glb_materials(glb_path)
            clip_src = pack_clips_luau(poses, meta["joints"])
            req_bones = sorted({b for c in poses.values() for b in c["joints"]})
            aliases = meta.get("skin_aliases", {})

            header = (
                f"local key = {json.dumps(k)}\n"
                f"local assetId = {int(asset_ids[k])}\n"
                f"local palette = {payload_luau(palette)}\n"
                f"local joints = {payload_luau(meta['joints'])}\n"
                f"local requiredBones = {payload_luau(req_bones)}\n"
                f"local aliases = {payload_luau(aliases)}\n"
                f"local clipSource = {json.dumps(clip_src)}\n"
            )
            res = mcp.call_tool(
                "execute_luau",
                {"studio_id": studio_id, "datamodel_type": "Edit", "code": header + STAGE_LUAU},
                timeout=90.0,
            )
            print(" ", res, flush=True)
    finally:
        mcp.close()


if __name__ == "__main__":
    main()
