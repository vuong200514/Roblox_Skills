#!/usr/bin/env python3
"""Run any blender-* skill script in headless Blender and print only its UTF-8 JSON result.

Antigravity-enhanced host runner (Python 3.9+, no bpy required on host):
  - Auto-discovers Blender across BLENDER_EXE, PATH, D:\Blender\blender.exe, C:/D: Program Files,
    AppData, Steam, and Windows Registry App Paths.
  - Resolves SCRIPT.py by exact path, CWD-relative path, <skills_dir>/<skill>/scripts/<name>.py,
    or bare script name (e.g. qa_check.py, review_shots.py, export_asset.py).
  - Supports --import FILE (.glb/.gltf/.fbx/.obj) to load a mesh into an empty scene before SCRIPT.py!

Usage:
  python run_in_blender.py [--blend FILE.blend] [--import MODEL.glb] [--user-prefs] SCRIPT.py [-- script args]
  python run_in_blender.py --expr "import bpy; print(bpy.app.version_string)"
  python run_in_blender.py --which          # print the Blender executable path
  python run_in_blender.py --list-scripts   # list all available blender-* skill scripts
Exit code: 0 ok, 1 script error, 2 Blender not found.
"""
import glob
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

MARK = "@@JSON@@"
SKILLS_ROOT = pathlib.Path(__file__).resolve().parents[2]


def _ver(path):
    m = re.search(r"(\d+)\.(\d+)", path)
    return (int(m.group(1)), int(m.group(2))) if m else (0, 0)


def _registry_blender():
    if sys.platform != "win32":
        return None
    try:
        import winreg
        for hive in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
            try:
                with winreg.OpenKey(hive, r"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\blender.exe") as k:
                    val, _ = winreg.QueryValueEx(k, "")
                    if val and os.path.isfile(val):
                        return val
            except OSError:
                continue
    except Exception:
        pass
    return None


def find_blender():
    env = os.environ.get("BLENDER_EXE")
    if env and os.path.isfile(env):
        return env
    hit = shutil.which("blender")
    if hit:
        return hit
    reg = _registry_blender()
    if reg:
        return reg
    pats = {
        "win32": [
            r"D:\Blender\blender.exe",
            r"D:\Blender*\blender.exe",
            r"C:\Blender\blender.exe",
            r"C:\Blender*\blender.exe",
            r"C:\Program Files\Blender Foundation\Blender *\blender.exe",
            r"D:\Program Files\Blender Foundation\Blender *\blender.exe",
            os.path.expandvars(r"%LOCALAPPDATA%\Programs\Blender Foundation\Blender *\blender.exe"),
            r"C:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe",
            r"D:\SteamLibrary\steamapps\common\Blender\blender.exe",
        ],
        "darwin": [
            "/Applications/Blender*.app/Contents/MacOS/Blender",
            os.path.expanduser("~/Applications/Blender*.app/Contents/MacOS/Blender"),
        ],
    }.get(
        sys.platform,
        [
            "/usr/bin/blender",
            "/opt/blender*/blender",
            "/snap/bin/blender",
            os.path.expanduser("~/blender*/blender"),
        ],
    )
    found = [p for pat in pats for p in glob.glob(pat) if os.path.isfile(p)]
    if not found:
        return None
    # Prefer versioned paths first, otherwise keep explicit D:\Blender\blender.exe
    return max(found, key=lambda p: (_ver(p), p.lower().startswith("d:\\blender")))


def list_skill_scripts():
    items = []
    for p in sorted(SKILLS_ROOT.glob("blender-*/scripts/*.py")):
        if p.name != "_bpyx.py":
            items.append({"skill": p.parents[1].name, "script": p.name, "path": str(p)})
    return items


def resolve_script(raw: str) -> str:
    cand = pathlib.Path(raw)
    if cand.is_file():
        return str(cand.resolve())
    rel_skills = SKILLS_ROOT / raw
    if rel_skills.is_file():
        return str(rel_skills.resolve())
    # Match scripts/<name>.py or bare <name>.py across blender-* skills
    target_name = cand.name
    matches = [p for p in sorted(SKILLS_ROOT.glob(f"blender-*/scripts/{target_name}")) if p.is_file()]
    if len(matches) == 1:
        return str(matches[0].resolve())
    if len(matches) > 1:
        # Check if parent skill name was included in raw
        norm = raw.replace("\\", "/")
        narrowed = [p for p in matches if p.parents[1].name in norm]
        if len(narrowed) == 1:
            return str(narrowed[0].resolve())
    return raw


def _import_expr(model_path: str) -> str:
    abs_p = str(pathlib.Path(model_path).resolve())
    ext = pathlib.Path(abs_p).suffix.lower()
    return (
        "import bpy; "
        "bpy.ops.wm.read_factory_settings(use_empty=True); "
        f"p = {abs_p!r}; "
        + (
            "bpy.ops.import_scene.gltf(filepath=p)"
            if ext in (".glb", ".gltf")
            else "bpy.ops.import_scene.fbx(filepath=p)"
            if ext == ".fbx"
            else "bpy.ops.wm.obj_import(filepath=p)"
            if ext == ".obj"
            else "bpy.ops.wm.open_mainfile(filepath=p)"
        )
    )


def main():
    a = sys.argv[1:]
    rest = []
    if "--" in a:
        i = a.index("--")
        a, rest = a[:i], a[i + 1:]
    if "--list-scripts" in a:
        print(json.dumps({"ok": True, "scripts": list_skill_scripts()}, indent=2, ensure_ascii=False))
        return 0
    exe = find_blender()
    if not exe:
        print(json.dumps({"ok": False, "error": "Blender not found; set BLENDER_EXE"}))
        return 2
    if "--which" in a:
        print(exe)
        return 0

    cmd = [exe, "-b"]
    skip_idx = set()
    if "--blend" in a:
        bi = a.index("--blend")
        skip_idx.update({bi, bi + 1})
        cmd.append(a[bi + 1])
    if "--user-prefs" in a:
        skip_idx.add(a.index("--user-prefs"))
    else:
        cmd.append("--factory-startup")
    cmd += ["--python-exit-code", "1"]

    if "--import" in a:
        ii = a.index("--import")
        skip_idx.update({ii, ii + 1})
        cmd += ["--python-expr", _import_expr(a[ii + 1])]

    if "--expr" in a:
        ei = a.index("--expr")
        skip_idx.update({ei, ei + 1})
        cmd += ["--python-expr", a[ei + 1]]
    else:
        scripts = [x for idx, x in enumerate(a) if idx not in skip_idx and x.endswith(".py")]
        if not scripts:
            print(__doc__)
            return 1
        cmd += ["-P", resolve_script(scripts[0])]
    cmd += ["--"] + rest

    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
    out = [ln[len(MARK):] for ln in p.stdout.splitlines() if ln.startswith(MARK)]
    if out:
        print("\n".join(out))
    elif "--expr" in a:
        noise = ("Blender ", "Read prefs", "Read blend", "Blender quit", "Color management")
        print("\n".join(ln for ln in p.stdout.splitlines() if ln and not ln.startswith(noise)))
    if p.returncode != 0 and not out:
        tail = (p.stderr or p.stdout).strip().splitlines()[-15:]
        print(json.dumps({"ok": False, "returncode": p.returncode, "log_tail": tail}, ensure_ascii=False))
    return 0 if p.returncode == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
