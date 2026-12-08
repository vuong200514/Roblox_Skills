#!/usr/bin/env python3
"""Minimal stdio client for Roblox Studio's built-in MCP server (StudioMCP).

Lets any agent or script drive a running, signed-in Studio from the shell, without
registering the server in the agent's own MCP config. Standard library only.

Studio side: Assistant > ... > Manage MCP Servers > "Enable Studio as MCP server".
Every tool except list_roblox_studios needs a studio_id; this client resolves it from
--studio (id, or a substring of the place name) or picks the only open Studio.

CLI:
  rbx_mcp.py tools                         list tool names and their input schemas
  rbx_mcp.py studios                       list open Studio instances
  rbx_mcp.py call <tool> '<json args>'     call any tool (studio_id filled in)
  rbx_mcp.py luau [--dm Edit|Server|Client] (--file F | --code C)
  rbx_mcp.py state | console | play start|stop
  rbx_mcp.py capture <out.png> [--json '{"camera_position":...}']
Common flags: --studio <id or name>, --timeout <s> (default 120)

Python:
  from rbx_mcp import Studio
  with Studio(place="base") as s:
      print(s.luau("return workspace:GetChildren()", dm="Edit"))
"""
from __future__ import annotations

import argparse
import base64
import collections
import json
import os
import queue
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

__version__ = "0.1.0"
IS_WIN = os.name == "nt"


def _find_studio_mcp() -> str:
    env = os.environ.get("RBX_STUDIO_MCP")
    if env:
        return env
    app_env = os.environ.get("RBX_STUDIO_APP")
    if IS_WIN:
        if app_env:
            ap = Path(app_env)
            cand = (ap.parent if ap.is_file() else ap) / "StudioMCP.exe"
            if cand.is_file():
                return str(cand)
        roots = [
            Path(os.environ.get("LOCALAPPDATA", str(Path.home() / "AppData" / "Local"))) / "Roblox",
            Path(os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)")) / "Roblox",
            Path(os.environ.get("PROGRAMFILES", r"C:\Program Files")) / "Roblox",
        ]
        found: list[Path] = []
        for r in roots:
            ver_dir = r / "Versions"
            if ver_dir.is_dir():
                found.extend(p for p in ver_dir.glob("version-*/StudioMCP.exe") if p.is_file())
        if found:
            found.sort(key=lambda p: p.stat().st_mtime, reverse=True)
            return str(found[0])
        try:
            import winreg  # type: ignore

            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Roblox\RobloxStudio") as k:
                content_dir, _ = winreg.QueryValueEx(k, "ContentFolder")
                cand = Path(str(content_dir)).resolve().parent / "StudioMCP.exe"
                if cand.is_file():
                    return str(cand)
        except Exception:
            pass
        bat = roots[0] / "mcp.bat"
        if bat.is_file():
            return str(bat)
        return str(roots[0] / "Versions" / "StudioMCP.exe")
    app = Path(app_env or "/Applications/RobloxStudio.app")
    mac_bin = app / "Contents" / "MacOS" / "StudioMCP"
    if mac_bin.exists():
        return str(mac_bin)
    user_bin = Path.home() / "Applications" / "RobloxStudio.app" / "Contents" / "MacOS" / "StudioMCP"
    if user_bin.exists():
        return str(user_bin)
    return str(mac_bin)


BINARY = _find_studio_mcp()


class MCPError(RuntimeError):
    pass


class Studio:
    """One StudioMCP proxy process, one MCP session, bound to one Studio instance."""

    def __init__(
        self,
        studio: str | None = None,
        place: str | None = None,
        timeout: float = 120.0,
        cmd: list[str] | str | Path | None = None,
    ):
        self.want = studio or place
        # place= matches whole names only: a substring would bind the agent's "Obby.rbxl" to the
        # user's open "MyObby" window. The substring fallback is for the hand-typed --studio flag.
        self.loose = place is None
        self.timeout = timeout
        self._cmd = cmd
        self.proc: subprocess.Popen | None = None
        self.studio_id: str | None = None
        self._id = 0
        self._buf = b""
        self._rx_queue: queue.Queue[bytes | None] = queue.Queue()
        self._stderr_tail: collections.deque[str] = collections.deque(maxlen=30)

    # -- transport -------------------------------------------------------------
    def __enter__(self) -> "Studio":
        self.open()
        return self

    def __exit__(self, *exc) -> None:
        self.close()

    def _spawn_cmd(self, binary: str | Path | list[str]) -> list[str]:
        if isinstance(binary, list):
            return [str(x) for x in binary]
        b_str = str(binary)
        if IS_WIN and b_str.lower().endswith((".bat", ".cmd")):
            return ["cmd.exe", "/d", "/c", b_str]
        return [b_str]

    def open(self) -> "Studio":
        if self._cmd is not None:
            spawn_args = self._spawn_cmd(self._cmd)
        else:
            binary = os.environ.get("RBX_STUDIO_MCP") or BINARY
            if not Path(binary).exists():
                binary = _find_studio_mcp()
            if not Path(binary).exists():
                raise MCPError(f"StudioMCP not found at {binary} (install Roblox Studio or set RBX_STUDIO_MCP)")
            spawn_args = self._spawn_cmd(binary)
        self._buf = b""
        self._rx_queue = queue.Queue()
        self._stderr_tail.clear()
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0) if IS_WIN else 0
        self.proc = subprocess.Popen(
            spawn_args,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            bufsize=0,
            creationflags=flags,
        )
        proc = self.proc

        def _read_stdout() -> None:
            assert proc.stdout is not None
            try:
                while True:
                    line = proc.stdout.readline()
                    if not line:
                        break
                    self._rx_queue.put(line)
            except Exception:
                pass
            finally:
                self._rx_queue.put(None)

        def _read_stderr() -> None:
            assert proc.stderr is not None
            try:
                for raw in proc.stderr:
                    txt = raw.decode("utf-8", errors="replace").strip()
                    if txt:
                        self._stderr_tail.append(txt[:400])
            except Exception:
                pass

        threading.Thread(target=_read_stdout, name="rbx-mcp-stdout", daemon=True).start()
        threading.Thread(target=_read_stderr, name="rbx-mcp-stderr", daemon=True).start()
        try:
            r = self._request(
                "initialize",
                {
                    "protocolVersion": "2025-06-18",
                    "capabilities": {},
                    "clientInfo": {"name": "rbx_mcp", "version": __version__},
                },
                30,
            )
            if "result" not in r:
                raise MCPError(f"initialize failed: {r}")
            self._send({"jsonrpc": "2.0", "method": "notifications/initialized"})
        except BaseException:
            self.close()
            raise
        return self

    def close(self) -> None:
        proc = self.proc
        self.proc = None
        if not proc:
            return
        for stream in (proc.stdin,):
            if stream:
                try:
                    stream.close()
                except Exception:
                    pass
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(5)
            except subprocess.TimeoutExpired:
                if IS_WIN:
                    subprocess.run(
                        ["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                        capture_output=True,
                        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                    )
                proc.kill()
                try:
                    proc.wait(2)
                except Exception:
                    pass
        for stream in (proc.stdout, proc.stderr):
            if stream:
                try:
                    stream.close()
                except Exception:
                    pass

    def _send(self, obj: dict) -> None:
        if not self.proc or not self.proc.stdin or self.proc.poll() is not None:
            raise MCPError("StudioMCP closed the connection")
        try:
            self.proc.stdin.write((json.dumps(obj) + "\n").encode("utf-8"))
            self.proc.stdin.flush()
        except (BrokenPipeError, OSError) as e:
            raise MCPError(f"StudioMCP closed the connection: {e}") from e

    def _readline(self, deadline: float) -> bytes | None:
        if b"\n" in self._buf:
            line, self._buf = self._buf.split(b"\n", 1)
            return line.rstrip(b"\r")
        while True:
            left = deadline - time.time()
            if left <= 0:
                return None
            try:
                chunk = self._rx_queue.get(timeout=min(left, 0.25))
            except queue.Empty:
                if self.proc is None or (self.proc.poll() is not None and self._rx_queue.empty()):
                    detail = f" ({'; '.join(self._stderr_tail)})" if self._stderr_tail else ""
                    raise MCPError(f"StudioMCP closed the connection{detail}")
                continue
            if chunk is None:
                detail = f" ({'; '.join(self._stderr_tail)})" if self._stderr_tail else ""
                raise MCPError(f"StudioMCP closed the connection{detail}")
            self._buf += chunk
            if b"\n" in self._buf:
                line, self._buf = self._buf.split(b"\n", 1)
                return line.rstrip(b"\r")

    def _request(self, method: str, params: dict | None = None, timeout: float | None = None) -> dict:
        self._id += 1
        rid = self._id
        msg: dict = {"jsonrpc": "2.0", "id": rid, "method": method}
        if params is not None:
            msg["params"] = params
        self._send(msg)
        wait_s = timeout if timeout is not None else self.timeout
        deadline = time.time() + wait_s
        while True:
            line = self._readline(deadline)
            if line is None:
                raise MCPError(f"{method}: no answer in {wait_s:.0f}s")
            if not line.strip():
                continue
            try:
                obj = json.loads(line.decode("utf-8", errors="replace"))
            except json.JSONDecodeError:
                continue
            if isinstance(obj, dict) and obj.get("id") == rid:
                return obj
            # notifications (tools/list_changed, logs) are ignored

    # -- MCP -------------------------------------------------------------------
    def tools(self) -> list[dict]:
        return self._request("tools/list", {}).get("result", {}).get("tools", [])

    def raw_call(self, name: str, args: dict | None = None, timeout: float | None = None) -> dict:
        r = self._request("tools/call", {"name": name, "arguments": args or {}}, timeout)
        if "error" in r:
            raise MCPError(f"{name}: {r['error']}")
        return r["result"]

    def studios(self) -> list[dict]:
        res = self.raw_call("list_roblox_studios")
        txt = "".join(c.get("text", "") for c in res.get("content", []) if c.get("type") == "text")
        try:
            data = json.loads(txt)
        except json.JSONDecodeError:
            return []
        return data.get("studios", data if isinstance(data, list) else [])

    def bind(self) -> str:
        if self.studio_id:
            return self.studio_id
        # A fresh proxy can list no Studio for a few seconds while Studios reconnect: retry briefly.
        found: list[dict] = []
        for _ in range(8):
            found = self.studios()
            if found and (not self.want or self._match(found)):
                break
            time.sleep(1.5)
        if not found:
            raise MCPError("no Studio connected: open a place in Studio and enable Assistant > Manage MCP Servers > "
                           "'Enable Studio as MCP server'")
        pick = None
        if self.want:
            pick = self._match(found)
            if pick is None:
                raise MCPError(f"no Studio matches {self.want!r}: {found}")
        elif len(found) == 1:
            pick = found[0]
        else:
            raise MCPError(f"{len(found)} Studios open, pass --studio <id or place name>: {found}")
        self.studio_id = str(pick.get("studio_id") or pick.get("studioId") or pick.get("id"))
        return self.studio_id

    def _match(self, found: list[dict]) -> dict | None:
        w = str(self.want).lower()
        # A local place may be listed as "arena" or "arena.rbxl": accept the file stem too.
        stem = w.rsplit(".", 1)[0] if w.endswith((".rbxl", ".rbxlx")) else w
        rows = [(s, [str(v).lower() for v in s.values()]) for s in found]
        exact = [s for s, fields in rows if any(f in (w, stem) or f.rsplit(".", 1)[0] == stem for f in fields)]
        loose = [s for s, fields in rows if any(w in f or (stem != w and stem in f) for f in fields)] if self.loose else []
        return (exact or loose or [None])[0]

    def call(self, name: str, args: dict | None = None, timeout: float | None = None) -> dict:
        a = dict(args or {})
        a.setdefault("studio_id", self.bind())
        # Several proxies share one port: the first hosts, later ones relay through it. When the host
        # exits, Studio reconnects to a new host within seconds; until then calls report no Studio.
        deadline = time.time() + 45
        while True:
            res = self.raw_call(name, a, timeout)
            if not (res.get("isError") and "No Roblox Studio instances are connected" in self.text(res)):
                return res
            if time.time() > deadline:
                return res
            time.sleep(2)

    # -- helpers ---------------------------------------------------------------
    @staticmethod
    def text(res: dict) -> str:
        return "\n".join(c.get("text", "") for c in res.get("content", []) if c.get("type") == "text")

    def luau(self, code: str, dm: str = "Edit", timeout: float | None = None) -> str:
        """Run Luau in the Edit, Server or Client data model; return the tool's text output.

        Raises MCPError when the tool reports an error (isError)."""
        res = self.call("execute_luau", {"code": code, "datamodel_type": dm}, timeout)
        out = self.text(res)
        if res.get("isError"):
            raise MCPError(f"execute_luau ({dm}) failed: {out}")
        return out

    def capture(self, out: str | Path, extra: dict | None = None) -> Path:
        """Save the edit-time viewport as PNG. extra: camera_position and look_at_position ([x, y, z])."""
        self._cap = getattr(self, "_cap", 0) + 1
        res = self.call("screen_capture", {"capture_id": f"ScreenCapture_{self._cap}", **(extra or {})})
        for c in res.get("content", []):
            if c.get("type") == "image":
                p = Path(out)
                p.parent.mkdir(parents=True, exist_ok=True)
                data = base64.b64decode(c["data"])
                p.write_bytes(data)
                if p.suffix.lower() == ".png" and not data.startswith(b"\x89PNG"):
                    _to_png(p)  # the tool may send JPEG; rbx_review's fallback reader needs PNG
                return p
        raise MCPError(f"screen_capture returned no image: {self.text(res)[:400]}")


def _to_png(p: Path) -> None:
    """Re-encode an image file in place as PNG (Pillow, magick, Windows System.Drawing, or macOS sips)."""
    try:
        from PIL import Image  # type: ignore

        with Image.open(p) as im:
            im.load()
            im.save(p, "PNG")
        return
    except ImportError:
        pass
    sips = shutil.which("sips")
    if sips:
        subprocess.run([sips, "-s", "format", "png", str(p), "--out", str(p)], capture_output=True, check=True)
        return
    magick = shutil.which("magick")
    if magick:
        subprocess.run([magick, str(p), f"PNG:{p}"], capture_output=True, check=True)
        return
    if os.name == "nt":
        ps = (
            "Add-Type -AssemblyName System.Drawing; "
            "$p = $args[0]; $tmp = $p + '.tmp.png'; "
            "$img = [System.Drawing.Image]::FromFile($p); "
            "try { $img.Save($tmp, [System.Drawing.Imaging.ImageFormat]::Png) } finally { $img.Dispose() }; "
            "Move-Item -Force -LiteralPath $tmp -Destination $p"
        )
        subprocess.run(
            ["powershell", "-NoProfile", "-NonInteractive", "-Command", ps, str(p.resolve())],
            capture_output=True,
            check=True,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        return
    raise RuntimeError("cannot re-encode image to PNG: install Pillow or ImageMagick")


def _main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd")
    ap.add_argument("rest", nargs="*")
    ap.add_argument("--studio")
    ap.add_argument("--dm", default="Edit", choices=["Edit", "Server", "Client"])
    ap.add_argument("--file")
    ap.add_argument("--code")
    ap.add_argument("--json", default="{}")
    ap.add_argument("--timeout", type=float, default=120.0)
    a = ap.parse_args(argv)
    with Studio(studio=a.studio, timeout=a.timeout) as s:
        if a.cmd == "tools":
            tools = s.tools()
            if not tools:
                print("rbx_mcp: tools/list is empty: StudioMCP lists tools only while a Studio with the MCP "
                      "server enabled is connected", file=sys.stderr)
            for t in tools:
                print(json.dumps({"name": t["name"], "input": t.get("inputSchema", {}).get("properties", {})}))
        elif a.cmd == "studios":
            print(json.dumps(s.studios(), indent=1))
        elif a.cmd == "call":
            name, args = a.rest[0], json.loads(a.rest[1]) if len(a.rest) > 1 else {}
            res = s.call(name, args)
            print(json.dumps({k: v for k, v in res.items()}, indent=1)[:20000])
            return 1 if res.get("isError") else 0
        elif a.cmd == "luau":
            code = Path(a.file).read_text(encoding="utf-8-sig") if a.file else a.code
            if not code:
                ap.error("luau needs --file or --code")
            print(s.luau(code, a.dm))
        elif a.cmd == "state":
            print(s.text(s.call("get_studio_state")))
        elif a.cmd == "console":
            print(s.text(s.call("get_console_output")))
        elif a.cmd == "play":
            from rbx_play import play_args  # argument names come from the tool's own schema
            want = (a.rest[0] if a.rest else "start").lower()
            res = s.call("start_stop_play", {**play_args(s, want == "start"), **json.loads(a.json)})
            print(s.text(res))
        elif a.cmd == "capture":
            print(s.capture(a.rest[0] if a.rest else "capture.png", json.loads(a.json)))
        else:
            ap.error(f"unknown command {a.cmd}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(_main(sys.argv[1:]))
    except MCPError as e:
        print(f"rbx_mcp: {e}", file=sys.stderr)
        sys.exit(2)
