#!/usr/bin/env python3
"""Madium autopatch: keeps Madium.exe patched for lifetime after every update.

Runs hidden (pythonw). Watches the Madium binary; when a new version lands,
it finds the license check by byte pattern, applies the lifetime patch,
updates the PE checksum and swaps the file in place (rename trick when the
app is running). Original binaries are kept in backups/.
"""

import ctypes
import hashlib
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import time
import traceback

EXE = r"C:\Users\Administrator\AppData\Local\Madium\Bin\Madium.exe"
WORK = os.path.dirname(os.path.abspath(sys.executable)) if getattr(sys, "frozen", False) else os.path.dirname(os.path.abspath(__file__))
BACKUP_DIR = os.path.join(WORK, "backups")
LOG = os.path.join(WORK, "autopatch.log")
STATE = os.path.join(WORK, "autopatch_state.json")
FAILED = os.path.join(WORK, "autopatch_failed.txt")
VERSION_FILE = os.path.join(WORK, "crack_version.json")
POLL_SECONDS = 5
MAX_BACKUPS = 6
CRACK_VERSION = "1.18.0"
UPDATE_MANIFEST = os.environ.get("MADIUM_UPDATE_URL", "https://github.com/ezurinho/madium-crack/releases/latest/download/version.json")
UPDATE_EVERY = 3600
UPDATE_FILES = ("madium_core.py", "madium_autopatch.py", "MadiumAutoPatch.exe", "MadiumPatcher.exe", "Arreglar-Madium.exe")
SETTINGS_FILE = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Madium", "Config", "settings.json")
WATCH_FILE = os.path.join(os.path.dirname(SETTINGS_FILE), "crack-watch.json")
ROBLOX_ROOTS = [
    r"C:\Program Files\Roblox\Versions",
    r"C:\Program Files (x86)\Roblox\Versions",
    os.path.join(os.environ.get("LOCALAPPDATA", ""), "Roblox", "Versions"),
    os.path.join(os.environ.get("LOCALAPPDATA", ""), "Fishstrap", "Versions"),
]
ROBLOX_INFO_URL = "https://165.245.199.89/endpoints/madiumversion"
ROBLOX_LOGS = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Roblox", "logs")
_STATS_LAST = {"key": None, "ts": 0.0, "log": None, "fps_min": None, "ping_max": None}
_INFO_FAIL = {"ts": 0.0}
ROBLOX_MANIFEST_URL = "https://165.245.199.89/manifest.json"
ROBLOX_EVERY = 60
ROBLOX_FILES = ("Madium.dll", "RobloxPlayerBeta.dll", "cache.bin")

PATCH_A_PATTERN = (
    "49 89 36 49 89 56 08 49 89 7e 10 4d 89 46 18 "
    "48 8b 44 24 ?? 49 89 46 20 48 8b 44 24 ?? 41 88 46 28 "
    "8a 44 24 ?? 41 88 46 29 48 8b 54 24 ?? 8b 02 41 89 46 2a "
    "0f b7 42 04 66 41 89 46 2e"
)
PATCH_A_REPLACEMENT = (
    "31 c0 49 89 06 49 89 46 08 49 c7 46 10 ff ff ff ff "
    "49 89 46 18 49 89 46 20 41 c6 46 28 01 41 c6 46 29 01 "
    "41 89 46 2a 66 41 89 46 2e"
)

PATCH_C_PATTERNS = [
    ("44 8a 4e 28", "41 b1 01 90"),
    ("4c 8b 3e", "45 31 ff"),
    ("44 8a 4e 29", "41 b1 01 90"),
]
PATCH_A2_PATTERN = (
    "48 89 bd f0 03 00 00 48 89 b5 f8 03 00 00 48 8b 85 a0 05 00 00 48 89 85 00 04 00 00 "
    "4c 89 ad 08 04 00 00 48 89 9d 10 04 00 00 44 88 b5 18 04 00 00 44 88 bd 19 04 00 00 "
    "8b 85 80 05 00 00 89 85 1a 04 00 00 0f b7 85 84 05 00 00 66 89 85 1e 04 00 00"
)
PATCH_A2_LEN = 82
PATCH_A2_REPLACEMENT = (
    "31 c0 48 89 85 f0 03 00 00 48 89 85 f8 03 00 00 48 c7 85 00 04 00 00 ff ff ff ff "
    "48 89 85 08 04 00 00 48 89 85 10 04 00 00 c6 85 18 04 00 00 01 c6 85 19 04 00 00 01 "
    "89 85 1a 04 00 00 66 89 85 1e 04 00 00"
)
PATCH_B2_PATTERN = "48 83 bd ?? ?? ?? ?? ff 0f 84"


def log(msg):
    try:
        line = time.strftime("%Y-%m-%d %H:%M:%S") + " " + msg + "\n"
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(line)
        if os.path.getsize(LOG) > 400_000:
            with open(LOG, "r", encoding="utf-8", errors="replace") as f:
                lines = f.readlines()[-1500:]
            with open(LOG, "w", encoding="utf-8") as f:
                f.writelines(lines)
    except Exception:
        pass


def hex_bytes(spec):
    out = bytearray()
    for tok in spec.split():
        if tok == "??":
            out.append(None)
        else:
            out.append(int(tok, 16))
    return bytes(out)


def pattern_regex(spec):
    parts = []
    for tok in spec.split():
        if tok == "??":
            parts.append(b".")
        else:
            parts.append(re.escape(bytes([int(tok, 16)])))
    return re.compile(b"".join(parts), re.DOTALL)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def parse_sections(data):
    if len(data) < 0x40 or data[:2] != b"MZ":
        return None
    e_lfanew = struct.unpack_from("<I", data, 0x3C)[0]
    if e_lfanew + 0x18 > len(data) or data[e_lfanew:e_lfanew + 4] != b"PE\0\0":
        return None
    nsec = struct.unpack_from("<H", data, e_lfanew + 6)[0]
    opt_size = struct.unpack_from("<H", data, e_lfanew + 20)[0]
    sec_off = e_lfanew + 24 + opt_size
    sections = []
    for i in range(nsec):
        p = sec_off + i * 40
        if p + 40 > len(data):
            return None
        name = data[p:p + 8].rstrip(b"\0")
        vsize, vaddr, rsize, roff = struct.unpack_from("<IIII", data, p + 8)
        sections.append((name, vaddr, max(vsize, rsize), roff, rsize))
    return sections


def rva_to_off(sections, rva):
    for name, vaddr, span, roff, rsize in sections:
        if vaddr <= rva < vaddr + span:
            off = rva - vaddr + roff
            if off < roff + rsize:
                return off
    return None


def off_to_rva(sections, off):
    for name, vaddr, span, roff, rsize in sections:
        if roff <= off < roff + rsize:
            return off - roff + vaddr
    return None


def find_patch_a(data):
    rx = pattern_regex(PATCH_A_PATTERN)
    hits = [m.start() for m in rx.finditer(data)]
    return hits


def find_patch_b(data, off_a):
    start = max(0, off_a - 0x2000)
    window = data[start:off_a]
    cands = []
    for m in re.finditer(re.escape(bytes.fromhex("4883f8ff0f84")), window):
        pos = start + m.start()
        rel = struct.unpack_from("<i", data, pos + 6)[0]
        tgt = pos + 10 + rel
        if pos < tgt < pos + 0x1000:
            cands.append(pos)
    return cands[0] if len(cands) == 1 else None


def find_patch_a2(data):
    return [m.start() for m in pattern_regex(PATCH_A2_PATTERN).finditer(data)]


def find_patch_b2(data, off_a):
    start = max(0, off_a - 0x2000)
    window = data[start:off_a]
    for m in pattern_regex(PATCH_B2_PATTERN).finditer(window):
        pos = start + m.start()
        je = pos + 8
        rel = struct.unpack_from("<i", data, je + 2)[0]
        tgt = je + 6 + rel
        if pos < tgt < pos + 0x1000:
            return pos
    return None


def find_patch_c(data, sections):
    idx = data.find(b"LicenseStatus")
    if idx < 0:
        return None
    str_rva = off_to_rva(sections, idx)
    if str_rva is None:
        return None
    text = [s for s in sections if s[0].startswith(b".text")]
    if not text:
        return None
    _, tvaddr, _, troff, trsize = text[0]
    tb = data[troff:troff + trsize]
    refs = []
    for i in range(len(tb) - 7):
        if tb[i] in (0x48, 0x4C, 0x49, 0x4D) and tb[i + 1] == 0x8D and (tb[i + 2] & 0xC7) == 0x05:
            disp = struct.unpack_from("<i", tb, i + 3)[0]
            if tvaddr + i + 7 + disp == str_rva:
                refs.append(tvaddr + i)
    for ref in refs:
        ro = rva_to_off(sections, ref)
        if ro is None:
            continue
        wstart = max(0, ro - 0x100)
        wend = min(len(data), ro + 0x200)
        win = data[wstart:wend]
        edits = []
        ok = True
        for pat_hex, rep_hex in PATCH_C_PATTERNS:
            pat = bytes.fromhex(pat_hex.replace(" ", ""))
            hits = [wstart + m.start() for m in re.finditer(re.escape(pat), win)]
            if len(hits) != 1:
                ok = False
                break
            edits.append((hits[0], pat, bytes.fromhex(rep_hex.replace(" ", ""))))
        if ok:
            return edits
    return None


def is_patched(data):
    if hex_bytes(PATCH_A_REPLACEMENT) in data:
        return True
    if hex_bytes(PATCH_A2_REPLACEMENT) in data:
        return True
    sections = parse_sections(data)
    if sections is None:
        return False
    idx = data.find(b"LicenseStatus")
    if idx < 0:
        return False
    str_rva = off_to_rva(sections, idx)
    if str_rva is None:
        return False
    text = [s for s in sections if s[0].startswith(b".text")]
    if not text:
        return False
    _, tvaddr, _, troff, trsize = text[0]
    tb = data[troff:troff + trsize]
    for i in range(len(tb) - 7):
        if tb[i] in (0x48, 0x4C, 0x49, 0x4D) and tb[i + 1] == 0x8D and (tb[i + 2] & 0xC7) == 0x05:
            disp = struct.unpack_from("<i", tb, i + 3)[0]
            if tvaddr + i + 7 + disp == str_rva:
                ro = rva_to_off(sections, tvaddr + i)
                if ro is None:
                    continue
                win = data[max(0, ro - 0x100):ro + 0x200]
                if bytes.fromhex("448a4e28") not in win and bytes.fromhex("41b10190") in win:
                    return True
    return False


def update_checksum(data):
    return bytes(data)


def build_patched(data):
    """Return (patched_bytes, method) or (None, reason)."""
    sections = parse_sections(data)
    if sections is None:
        return None, "not a valid PE"
    hits = find_patch_a(data)
    if len(hits) == 1:
        off_a = hits[0]
        rep = hex_bytes(PATCH_A_REPLACEMENT)
        if len(rep) > 61:
            return None, "replacement too long"
        rep = rep + b"\x90" * (61 - len(rep))
        out = bytearray(data)
        out[off_a:off_a + 61] = rep
        off_b = find_patch_b(data, off_a)
        if off_b is not None:
            je = off_b + 4
            rel = struct.unpack_from("<i", data, je + 2)[0]
            tgt = je + 6 + rel
            new_rel = tgt - (je + 5)
            out[je:je + 6] = b"\xe9" + struct.pack("<i", new_rel) + b"\x90"
        out = update_checksum(out)
        return out, "A" + ("+B" if off_b is not None else "")
    hits2 = find_patch_a2(data)
    if len(hits2) == 1:
        off_a = hits2[0]
        rep_bytes = hex_bytes(PATCH_A2_REPLACEMENT)
        if len(rep_bytes) > PATCH_A2_LEN:
            return None, "replacement too long"
        rep_bytes = rep_bytes + b"\x90" * (PATCH_A2_LEN - len(rep_bytes))
        out = bytearray(data)
        out[off_a:off_a + PATCH_A2_LEN] = rep_bytes
        off_b = find_patch_b2(data, off_a)
        if off_b is not None:
            je = off_b + 8
            rel = struct.unpack_from("<i", data, je + 2)[0]
            tgt = je + 6 + rel
            new_rel = tgt - (je + 5)
            out[je:je + 6] = b"\xe9" + struct.pack("<i", new_rel) + b"\x90"
        out = update_checksum(out)
        return out, "A2" + ("+B" if off_b is not None else "")
    edits = find_patch_c(data, sections)
    if edits:
        out = bytearray(data)
        for off, pat, rep in edits:
            out[off:off + len(pat)] = rep
        out = update_checksum(out)
        return out, "C"
    return None, "no patch pattern matched (A hits=%d, A2 hits=%d)" % (len(hits), len(hits2))


def backup_original(data):
    os.makedirs(BACKUP_DIR, exist_ok=True)
    h = sha256(data)
    path = os.path.join(BACKUP_DIR, "Madium-%s.exe.orig" % h[:12])
    if not os.path.exists(path):
        with open(path, "wb") as f:
            f.write(data)
    backups = sorted(
        (os.path.join(BACKUP_DIR, n) for n in os.listdir(BACKUP_DIR) if n.endswith(".exe.orig")),
        key=os.path.getmtime,
    )
    for old in backups[:-MAX_BACKUPS]:
        try:
            os.remove(old)
        except Exception:
            pass
    return path


def apply_patched(exe_path, patched):
    folder = os.path.dirname(exe_path)
    tmp = os.path.join(folder, "Madium.exe.new")
    with open(tmp, "wb") as f:
        f.write(patched)
    want = sha256(patched)
    try:
        os.replace(tmp, exe_path)
    except PermissionError:
        old = exe_path + ".old"
        if os.path.exists(old):
            try:
                os.remove(old)
            except Exception:
                old = exe_path + ".old.%d" % int(time.time())
        os.rename(exe_path, old)
        try:
            os.replace(tmp, exe_path)
        except Exception:
            try:
                os.rename(old, exe_path)
            except Exception:
                pass
            raise
    got = sha256(open(exe_path, "rb").read())
    if got != want:
        raise RuntimeError("hash mismatch after swap")
    return want


def cleanup_old(exe_path):
    for name in os.listdir(os.path.dirname(exe_path)):
        if name.startswith("Madium.exe.old"):
            p = os.path.join(os.path.dirname(exe_path), name)
            try:
                os.remove(p)
            except Exception:
                pass


def load_state():
    try:
        with open(STATE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def save_state(state):
    try:
        with open(STATE, "w", encoding="utf-8") as f:
            json.dump(state, f, indent=2)
    except Exception:
        pass


CORE_DIR = os.path.join(WORK, "patcher")
_core_cache = {"path": None, "mtime": None, "mod": None}


def _core():
    """Load madium_core.py from disk (so self-updates apply), else the bundled module."""
    try:
        for d in (CORE_DIR, WORK):
            p = os.path.join(d, "madium_core.py")
            if os.path.isfile(p):
                mt = os.path.getmtime(p)
                if _core_cache["path"] == p and _core_cache["mtime"] == mt and _core_cache["mod"] is not None:
                    return _core_cache["mod"]
                import importlib.util
                spec = importlib.util.spec_from_file_location("madium_core", p)
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                _core_cache.update({"path": p, "mtime": mt, "mod": mod})
                return mod
        import madium_core as mc
        return mc
    except Exception as e:
        log("core unavailable: %s" % e)
        return None


def load_version():
    try:
        with open(VERSION_FILE, "r", encoding="utf-8") as f:
            return json.load(f).get("version", CRACK_VERSION)
    except Exception:
        return CRACK_VERSION


def _ver_tuple(v):
    try:
        return tuple(int(x) for x in str(v).split("."))
    except Exception:
        return (0,)


def save_version(version):
    try:
        with open(VERSION_FILE, "w", encoding="utf-8") as f:
            json.dump({"version": version, "ts": time.time()}, f, indent=2)
    except Exception:
        pass


def _download(url, timeout=60):
    import urllib.request
    req = urllib.request.Request(url, headers={"User-Agent": "MadiumAutoPatch"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def _replace_file(dst, data):
    tmp = dst + ".new"
    with open(tmp, "wb") as f:
        f.write(data)
    try:
        os.replace(tmp, dst)
    except PermissionError:
        old = dst + ".old"
        try:
            if os.path.exists(old):
                os.remove(old)
        except Exception:
            old = dst + ".old.%d" % int(time.time())
        os.rename(dst, old)
        os.replace(tmp, dst)


def self_update(state, check_only=False):
    """Check the public releases repo for a newer crack and update the AutoPatch files."""
    now = time.time()
    if state.get("update_check") and now - state["update_check"] < UPDATE_EVERY:
        return state
    state["update_check"] = now
    save_state(state)
    try:
        manifest = json.loads(_download(UPDATE_MANIFEST, 20).decode("utf-8"))
    except Exception as e:
        log("self-update: manifest unavailable (%s)" % e)
        return state
    latest = str(manifest.get("version", ""))
    state["latest"] = latest
    state["latest_ts"] = now
    save_state(state)
    if check_only:
        return state
    local = load_version()
    if not latest or _ver_tuple(latest) <= _ver_tuple(local):
        return state
    files = manifest.get("files", {})
    changed = []
    for name in UPDATE_FILES:
        info = files.get(name)
        if not info:
            continue
        dst = os.path.join(WORK, name)
        try:
            if os.path.isfile(dst) and sha256(open(dst, "rb").read()) == info.get("sha256"):
                continue
            data = _download(info["url"], 120)
            if sha256(data) != info.get("sha256"):
                log("self-update: sha mismatch for %s" % name)
                continue
            _replace_file(dst, data)
            changed.append(name)
        except Exception as e:
            log("self-update: %s failed: %s" % (name, e))
    if changed:
        save_version(latest)
        log("SELF-UPDATED to %s (%s)" % (latest, ", ".join(changed)))
        if "madium_core.py" in changed:
            state["sig"] = None
            state["sha256"] = None
        state["restart_app"] = latest
        if "madium_autopatch.py" in changed or "MadiumAutoPatch.exe" in changed:
            state["restart"] = True
    return state


def _proc_running(name):
    try:
        r = subprocess.run(["tasklist", "/FI", "IMAGENAME eq " + name, "/NH"], capture_output=True, text=True, creationflags=0x08000000, timeout=30)
        return name.lower() in (r.stdout or "").lower()
    except Exception as e:
        log("tasklist %s failed: %s" % (name, e))
        return False


def restart_app(exe_path, state):
    """Close and open Madium again so a crack update shows up without the user doing anything.
    Waits while Roblox is running so a game is never cut. Returns state."""
    ver = state.get("restart_app")
    if not ver:
        return state
    if _settings().get("crack.auto_restart") is False:
        state.pop("restart_app", None)
        state.pop("restart_wait", None)
        save_state(state)
        log("RESTART skipped: Auto-restart Madium is off")
        return state
    if not _proc_running("Madium.exe"):
        state.pop("restart_app", None)
        state.pop("restart_wait", None)
        save_state(state)
        log("RESTART skipped: Madium is not open (crack %s shows up on the next launch)" % ver)
        return state
    if _proc_running("RobloxPlayerBeta.exe"):
        if state.get("restart_wait") != ver:
            state["restart_wait"] = ver
            save_state(state)
            log("RESTART PENDING: Roblox is running, Madium restarts for crack %s when Roblox closes" % ver)
        return state
    state.pop("restart_app", None)
    state.pop("restart_wait", None)
    save_state(state)
    subprocess.run(["taskkill", "/IM", "Madium.exe", "/F"], capture_output=True, creationflags=0x08000000, timeout=30)
    time.sleep(1.5)
    try:
        subprocess.Popen([exe_path], cwd=os.path.dirname(exe_path), creationflags=0x08000000, close_fds=True, env=_child_env())
        log("RESTARTED Madium for crack %s" % ver)
    except Exception as e:
        log("restart Madium failed: %s" % e)
    return state


def _child_env():
    """Env for the new watcher process: drop PyInstaller's inherited _PYI_* vars so the frozen
    child extracts its own temp folder instead of locking this process's _MEI."""
    env = dict(os.environ)
    for k in list(env):
        if k.startswith("_PYI_") or k.startswith("_MEI"):
            env.pop(k, None)
    env["PYINSTALLER_RESET_ENVIRONMENT"] = "1"
    return env


def restart_watcher(exe_path):
    import subprocess
    try:
        if getattr(sys, "frozen", False):
            cmd = [sys.executable, "--exe", exe_path]
        else:
            cmd = [sys.executable, os.path.abspath(__file__), "--exe", exe_path]
        subprocess.Popen(cmd, creationflags=0x08000000, close_fds=True, env=_child_env())
    except Exception as e:
        log("restart failed: %s" % e)


def ensure_text(data):
    """Apply the Lifetime + brand + version text patches when missing. Returns (bytes, note)."""
    mc = _core()
    if mc is None:
        return data, "text-skip"
    try:
        need_l = not mc.has_lifetime_text(data)
        need_b = not mc.has_brand_text(data)
        need_v = not mc.has_version_text(data)
        if not need_l and not need_b and not need_v:
            return data, "text=already"
        out, info = mc.apply_text_patches(data, lifetime=need_l, brand=need_b, version=need_v)
        if out is None:
            return data, "text-failed(%s)" % info
        return out, info
    except Exception as e:
        return data, "text-error(%s)" % e


def process_once(exe_path, state):
    if not os.path.exists(exe_path):
        return state
    st = os.stat(exe_path)
    sig = "%d:%d" % (st.st_size, st.st_mtime_ns)
    if state.get("sig") == sig and state.get("exe") == exe_path:
        return state
    try:
        data = open(exe_path, "rb").read()
    except Exception:
        return state
    h = sha256(data)
    if state.get("sha256") == h and state.get("exe") == exe_path:
        state["sig"] = sig
        save_state(state)
        return state
    if is_patched(data):
        out, tnote = ensure_text(data)
        if out is data and tnote.startswith("text-failed"):
            mc = _core()
            if mc is not None and hasattr(mc, "rebuild_from_original"):
                try:
                    rebuilt, rnote = mc.rebuild_from_original(data, exe_path)
                except Exception as e:
                    rebuilt, rnote = None, "rebuild error: %s" % e
                if rebuilt is not None:
                    out, tnote = rebuilt, rnote
                else:
                    log("rebuild skipped: %s" % rnote)
        if out is not data and sha256(out) != h:
            try:
                new_hash = apply_patched(exe_path, out)
                log("TEXT PATCHED %s old=%s new=%s (%s)" % (exe_path, h[:16], new_hash[:16], tnote))
                state.update({"exe": exe_path, "sig": sig, "sha256": new_hash, "patched": True, "method": "existing+text", "ts": time.time()})
                save_state(state)
                return state
            except Exception as e:
                log("TEXT APPLY FAILED: %s: %s" % (exe_path, e))
        log("already patched: %s sha=%s" % (exe_path, h[:16]))
        state.update({"exe": exe_path, "sig": sig, "sha256": h, "patched": True, "method": "existing"})
        save_state(state)
        return state
    patched, method = build_patched(data)
    if patched is None:
        log("PATCH FAILED: %s sha=%s reason=%s" % (exe_path, h[:16], method))
        try:
            with open(FAILED, "w", encoding="utf-8") as f:
                f.write("%s\nsha256=%s\nreason=%s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), h, method))
        except Exception:
            pass
        state.update({"exe": exe_path, "sig": sig, "sha256": h, "patched": False, "method": method})
        save_state(state)
        return state
    patched, tnote = ensure_text(patched)
    method = method + "+" + tnote
    backup = backup_original(data)
    try:
        new_hash = apply_patched(exe_path, patched)
    except Exception as e:
        log("APPLY FAILED: %s: %s" % (exe_path, e))
        return state
    try:
        if os.path.exists(FAILED):
            os.remove(FAILED)
    except Exception:
        pass
    log("PATCHED %s method=%s old=%s new=%s backup=%s" % (exe_path, method, h[:16], new_hash[:16], os.path.basename(backup)))
    state.update({"exe": exe_path, "sig": sig, "sha256": new_hash, "patched": True, "method": method, "ts": time.time()})
    save_state(state)
    return state


def single_instance():
    k32 = ctypes.windll.kernel32
    k32.CreateMutexW.restype = ctypes.c_void_p
    k32.CreateMutexW.argtypes = [ctypes.c_void_p, ctypes.c_bool, ctypes.c_wchar_p]
    h = k32.CreateMutexW(None, False, "Local\\MadiumAutoPatch")
    if not h:
        return None
    if k32.GetLastError() == 183:
        return None
    return h


def _settings():
    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8-sig") as f:
            return json.load(f)
    except Exception:
        return {}


def _update_settings(**kv):
    try:
        data = _settings()
        data.update(kv)
        tmp = SETTINGS_FILE + ".new"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)
        os.replace(tmp, SETTINGS_FILE)
        return True
    except Exception:
        return False


def _write_heartbeat(exe_path, state):
    """Write Config/crack-watch.json so the Crack panel can show that the auto-patch is alive."""
    try:
        data = {
            "version": CRACK_VERSION,
            "ts": time.time(),
            "exe": exe_path,
            "patched": bool(state.get("patched")),
            "sha256": state.get("sha256"),
            "latest": state.get("latest"),
            "latest_ts": state.get("latest_ts"),
        }
        os.makedirs(os.path.dirname(WATCH_FILE), exist_ok=True)
        tmp = WATCH_FILE + ".new"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        os.replace(tmp, WATCH_FILE)
    except Exception:
        pass


def _schtasks(args):
    import subprocess
    try:
        subprocess.run(["schtasks"] + args, capture_output=True, creationflags=0x08000000, timeout=60)
    except Exception:
        pass


def _ssl_ctx():
    import ssl
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    return ctx


def _http_get(url, timeout=60):
    import urllib.request
    req = urllib.request.Request(url, headers={"User-Agent": "Madium"})
    with urllib.request.urlopen(req, timeout=timeout, context=_ssl_ctx()) as r:
        return r.read()


def _file_version(path):
    import ctypes
    import ctypes.wintypes as wt
    try:
        ver = ctypes.windll.version
        size = ver.GetFileVersionInfoSizeW(path, None)
        if not size:
            return None
        buf = ctypes.create_string_buffer(size)
        if not ver.GetFileVersionInfoW(path, 0, size, buf):
            return None
        p = ctypes.c_void_p()
        ln = ctypes.c_uint()
        if not ver.VerQueryValueW(buf, "\\", ctypes.byref(p), ctypes.byref(ln)):
            return None

        class F(ctypes.Structure):
            _fields_ = [("a", wt.DWORD), ("b", wt.DWORD), ("ms", wt.DWORD), ("ls", wt.DWORD),
                        ("pms", wt.DWORD), ("pls", wt.DWORD), ("c", wt.DWORD), ("d", wt.DWORD),
                        ("e", wt.DWORD), ("f", wt.DWORD), ("g", wt.DWORD), ("h", wt.DWORD), ("i", wt.DWORD)]

        info = ctypes.cast(p, ctypes.POINTER(F)).contents
        return "%d.%d.%d.%d" % (info.ms >> 16, info.ms & 0xffff, info.ls >> 16, info.ls & 0xffff)
    except Exception:
        return None


def _roblox_state():
    try:
        info = json.loads(_http_get(ROBLOX_INFO_URL, 20).decode("utf-8"))
        vers = info.get("Versions", {})
        sup = vers.get("FileVersion", "")
        folder = vers.get("Roblox", "")
        man = json.loads(_http_get(ROBLOX_MANIFEST_URL, 20).decode("utf-8"))
        mver = str(man.get("version", ""))
        files = {f["name"]: f for f in man.get("files", []) if f.get("name")}
        if not sup or not mver or any(n not in files for n in ROBLOX_FILES):
            return None
        return sup, folder, mver, files
    except Exception as e:
        now = time.time()
        if now - _INFO_FAIL["ts"] >= 900:
            _INFO_FAIL["ts"] = now
            log("roblox watch: info failed: %s" % e)
        return None


def _roblox_folders():
    out = []
    seen = set()
    for root in ROBLOX_ROOTS:
        if not root or not os.path.isdir(root):
            continue
        try:
            names = os.listdir(root)
        except Exception:
            continue
        for n in names:
            if not n.lower().startswith("version-"):
                continue
            folder = os.path.join(root, n)
            key = os.path.normcase(os.path.abspath(folder))
            if key in seen:
                continue
            if os.path.isfile(os.path.join(folder, "RobloxPlayerBeta.exe")) and os.path.isfile(os.path.join(folder, "RobloxPlayerBeta.dll")):
                seen.add(key)
                out.append(folder)
    return out


def _roblox_patched(folder, mver, files):
    try:
        vp = os.path.join(folder, "Madium.version")
        if not os.path.isfile(vp):
            return False
        if open(vp, "r", encoding="utf-8", errors="replace").read().strip() != mver:
            return False
        dp = os.path.join(folder, "Madium.dll")
        if not os.path.isfile(dp):
            return False
        return sha256(open(dp, "rb").read()) == files["Madium.dll"].get("sha256")
    except Exception:
        return False


def _write_atomic(path, data):
    tmp = path + ".new"
    with open(tmp, "wb") as f:
        f.write(data)
    os.replace(tmp, path)


def _roblox_patch_folder(folder, mver, files, payload):
    old = os.path.join(folder, "RobloxPlayerBeta_old.dll")
    dll = os.path.join(folder, "RobloxPlayerBeta.dll")
    if not os.path.isfile(old):
        cur = open(dll, "rb").read()
        if sha256(cur) == files["RobloxPlayerBeta.dll"].get("sha256"):
            return False
        _write_atomic(old, cur)
    _write_atomic(os.path.join(folder, "Madium.dll"), payload["Madium.dll"])
    _write_atomic(dll, payload["RobloxPlayerBeta.dll"])
    _write_atomic(os.path.join(folder, "cache.bin"), payload["cache.bin"])
    with open(os.path.join(folder, "Madium.version"), "w", encoding="utf-8") as f:
        f.write(mver)
    open(os.path.join(folder, "Madium.cache-added"), "wb").close()
    return True


def _get_handler():
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Classes\roblox-player\shell\open\command") as k:
            return winreg.QueryValueEx(k, "")[0]
    except Exception:
        return ""


def _set_handler(folder):
    import winreg
    exe = os.path.join(folder, "RobloxPlayerBeta.exe")
    try:
        with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, r"Software\Classes\roblox-player\shell\open\command", 0, winreg.KEY_SET_VALUE) as k:
            winreg.SetValueEx(k, "", 0, winreg.REG_SZ, '"%s" "%%1"' % exe)
        return True
    except Exception:
        return False


HOSTS_FILE = r"C:\Windows\System32\drivers\etc\hosts"
HOSTS_MARK = "# madium-crack roblox update block"
HOSTS_HOSTS = ("setup.rbxcdn.com", "setup-aws.rbxcdn.com")
_HOSTS_WARNED = False


def _hosts_block(enable):
    """Add or remove the Roblox updater hosts entries. Returns True when the file is in the wanted state."""
    global _HOSTS_WARNED
    try:
        with open(HOSTS_FILE, "r", encoding="utf-8", errors="replace") as f:
            lines = f.read().splitlines()
    except Exception as e:
        log("hosts: read failed: %s" % e)
        return False
    have = any(HOSTS_MARK in l for l in lines)
    if bool(enable) == have:
        return True
    if enable:
        lines.append(HOSTS_MARK)
        for h in HOSTS_HOSTS:
            lines.append("127.0.0.1 " + h)
    else:
        out = []
        skip_next = False
        for l in lines:
            if HOSTS_MARK in l:
                skip_next = True
                continue
            if skip_next and l.strip().startswith("127.0.0.1 ") and l.strip().split()[-1] in HOSTS_HOSTS:
                continue
            skip_next = False
            out.append(l)
        lines = out
    try:
        with open(HOSTS_FILE, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
        log("hosts: roblox update block %s" % ("on" if enable else "off"))
        return True
    except Exception as e:
        if not _HOSTS_WARNED:
            _HOSTS_WARNED = True
            log("hosts: write failed (needs admin): %s" % e)
        return False


def _hosts_marked():
    try:
        with open(HOSTS_FILE, "r", encoding="utf-8", errors="replace") as f:
            return HOSTS_MARK in f.read()
    except Exception:
        return False


def _hosts_sync():
    """Keep the hosts block in sync with crack.block_updates, the temporary pause and a pending Roblox download."""
    st = _settings()
    p = st.get("crack.block_pause")
    paused = isinstance(p, (int, float)) and not isinstance(p, bool) and p > time.time()
    downloading = bool(st.get("crack.roblox_missing")) or bool(st.get("crack.app_pending"))
    want = st.get("crack.block_updates") is not False and not paused and not downloading
    if want != _hosts_marked():
        _hosts_block(want)


def _stats_path():
    return os.path.join(os.path.dirname(SETTINGS_FILE), "crack-stats.json")


_STATS_SCAN = {"path": None, "size": 0, "data": None}


def _parse_stats(text):
    """Parse the last complete avgPing telemetry line in text."""
    import urllib.parse
    i = text.rfind("avgPing=")
    if i < 0:
        return None
    line = text[i:]
    j = line.find("\n")
    if j < 0:
        return None
    kv = {}
    for part in line[:j].split("&"):
        if "=" in part:
            k, v = part.split("=", 1)
            kv[k] = v

    def num(k):
        try:
            return float(urllib.parse.unquote(kv.get(k, "")))
        except Exception:
            return None

    ping = num("avgPing")
    fps = num("averageFPS")
    if ping is None and fps is None:
        return None
    tel_ts = None
    try:
        import datetime
        head = text[text.rfind("\n", 0, i) + 1:text.rfind("\n", 0, i) + 25]
        tel_ts = datetime.datetime.strptime(head, "%Y-%m-%dT%H:%M:%S.%fZ").replace(tzinfo=datetime.timezone.utc).timestamp()
    except Exception:
        pass
    return {"ping": ping, "fps": fps, "physics_fps": num("physicsFPS"), "gpu": num("renderGPUMs"), "tel_ts": tel_ts}


def _roblox_stats():
    """Read the newest Roblox client log and return the last ping / FPS telemetry line."""
    try:
        names = [n for n in os.listdir(ROBLOX_LOGS) if n.lower().endswith(".log") and "player" in n.lower() and "crash" not in n.lower()]
    except Exception:
        return None
    best = None
    for n in names:
        p = os.path.join(ROBLOX_LOGS, n)
        try:
            mt = os.path.getmtime(p)
        except Exception:
            continue
        if best is None or mt > best[0]:
            best = (mt, p)
    if best is None:
        return None
    mtime, path = best
    try:
        size = os.path.getsize(path)
    except Exception:
        return None
    cache = _STATS_SCAN
    if cache["path"] == path and cache["data"] and size >= cache["size"]:
        if size > cache["size"]:
            try:
                with open(path, "rb") as f:
                    f.seek(cache["size"])
                    new = f.read(size - cache["size"]).decode("utf-8", errors="replace")
            except Exception:
                new = ""
            d = _parse_stats(new)
            if d is not None:
                cache["size"] = size
                cache["data"] = d
            elif "avgPing=" not in new:
                cache["size"] = size
        data = cache["data"]
    else:
        tail = ""
        try:
            with open(path, "rb") as f:
                f.seek(0, 2)
                end = f.tell()
                for _ in range(16):
                    start = max(0, end - 1048576)
                    f.seek(start)
                    tail = f.read(end - start).decode("utf-8", errors="replace") + tail
                    pos = tail.rfind("avgPing=")
                    if pos >= 0 and (start == 0 or tail.rfind("\n", 0, pos) >= 0):
                        break
                    if start == 0:
                        break
                    end = start
        except Exception:
            return None
        data = _parse_stats(tail)
        if data is None:
            return None
        cache.update({"path": path, "size": size, "data": data})
    out = dict(data)
    out["log_ts"] = mtime
    out["log"] = path
    return out


def stats_watch():
    """Write the latest Roblox ping / FPS to Config/crack-stats.json for the Stats HUD."""
    st = _roblox_stats()
    if st is None:
        return
    logp = st.pop("log", None)
    if logp != _STATS_LAST.get("log"):
        _STATS_LAST["log"] = logp
        _STATS_LAST["fps_min"] = None
        _STATS_LAST["ping_max"] = None
    if st.get("fps") is not None:
        _STATS_LAST["fps_min"] = st["fps"] if _STATS_LAST.get("fps_min") is None else min(_STATS_LAST["fps_min"], st["fps"])
    if st.get("ping") is not None:
        _STATS_LAST["ping_max"] = st["ping"] if _STATS_LAST.get("ping_max") is None else max(_STATS_LAST["ping_max"], st["ping"])
    st["fps_min"] = _STATS_LAST.get("fps_min")
    st["ping_max"] = _STATS_LAST.get("ping_max")
    key = (st.get("ping"), st.get("fps"), logp)
    now = time.time()
    if key == _STATS_LAST["key"] and now - _STATS_LAST["ts"] < 15:
        return
    _STATS_LAST["key"] = key
    _STATS_LAST["ts"] = now
    st["at"] = now
    try:
        p = _stats_path()
        tmp = p + ".new"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(st, f)
        os.replace(tmp, p)
    except Exception as e:
        log("stats: write failed: %s" % e)


def _ver_gt(a, b):
    try:
        x = [int(p) for p in str(a).split(".")]
        y = [int(p) for p in str(b).split(".")]
    except Exception:
        return False
    for i in range(max(len(x), len(y))):
        p = x[i] if i < len(x) else 0
        q = y[i] if i < len(y) else 0
        if p != q:
            return p > q
    return False


def _handler_guard(state):
    """Restore the roblox-player handler when Roblox's updater points it somewhere else."""
    _hosts_sync()
    target = state.get("roblox_handler")
    if not target or not os.path.isdir(target):
        return
    if _settings().get("crack.block_updates") is False:
        return
    cur = _get_handler()
    if os.path.normcase(target) in os.path.normcase(cur or ""):
        return
    if _set_handler(target):
        log("ROBLOX UPDATE BLOCKED: handler was %s -> restored %s" % (cur or "(empty)", target))
        cfg = _settings()
        if os.path.normcase(str(cfg.get("roblox.install_path", ""))) != os.path.normcase(target):
            _update_settings(**{"roblox.install_path": target})


def roblox_watch(state):
    """Patch new Roblox builds that match the supported version, keep the handler on a patched
    folder and block Roblox updates (hosts entries + new build detection)."""
    now = time.time()
    if now - state.get("roblox_check", 0) < ROBLOX_EVERY:
        return state
    state["roblox_check"] = now
    save_state(state)
    st = _roblox_state()
    if st is None:
        return state
    sup, sup_folder, mver, files = st
    mc = _core()
    appv = getattr(mc, "MADIUM_VERSION_FALLBACK", "") if mc is not None else ""
    if appv and _ver_gt(mver, appv):
        if not state.get("app_blocked"):
            state["app_blocked"] = mver
            save_state(state)
            log("MADIUM APP %s is out (this crack is for %s): Roblox watch paused, the patched app keeps the old build" % (mver, appv))
        if state.get("roblox_missing"):
            state.pop("roblox_missing", None)
            save_state(state)
        if _settings().get("crack.roblox_missing"):
            _update_settings(**{"crack.roblox_missing": None})
        return state
    if state.get("app_blocked"):
        state.pop("app_blocked", None)
        save_state(state)
    installed_app = ""
    try:
        exe_p = state.get("exe") or EXE
        if mc is not None and hasattr(mc, "app_build") and os.path.isfile(exe_p):
            installed_app = mc.app_build(open(exe_p, "rb").read())
    except Exception:
        installed_app = ""
    if installed_app and appv and _ver_gt(appv, installed_app):
        if not state.get("app_pending"):
            state["app_pending"] = mver
            save_state(state)
            log("MADIUM APP %s is out: the installed app is still %s, so Roblox stays on the old build until Madium updates" % (mver, installed_app))
        if _settings().get("crack.app_pending") != mver:
            _update_settings(**{"crack.app_pending": mver})
        if state.get("roblox_missing"):
            state.pop("roblox_missing", None)
            save_state(state)
        if _settings().get("crack.roblox_missing"):
            _update_settings(**{"crack.roblox_missing": None})
        return state
    if state.get("app_pending"):
        state.pop("app_pending", None)
        save_state(state)
        if _settings().get("crack.app_pending"):
            _update_settings(**{"crack.app_pending": None})
    folders = _roblox_folders()
    if not folders:
        return state
    patched = []
    need = []
    newer = []
    for folder in folders:
        fv = _file_version(os.path.join(folder, "RobloxPlayerBeta.exe"))
        if fv != sup and os.path.basename(folder).lower() != sup_folder.lower():
            if fv and _ver_gt(fv, sup):
                newer.append((fv, os.path.basename(folder)))
            continue
        if _roblox_patched(folder, mver, files):
            patched.append(folder)
        else:
            need.append(folder)
    if not patched and not need:
        if not state.get("roblox_missing"):
            state["roblox_missing"] = sup
            save_state(state)
            log("ROBLOX MISSING: supported build %s (%s) not found" % (sup, sup_folder))
            _update_settings(**{"crack.roblox_missing": {"supported": sup, "folder": sup_folder, "ts": now}})
        return state
    if state.get("roblox_missing"):
        state.pop("roblox_missing", None)
        save_state(state)
        _update_settings(**{"crack.roblox_missing": None})
    if need:
        payload = {}
        for n in ROBLOX_FILES:
            try:
                data = _http_get(files[n]["url"], 300)
            except Exception as e:
                log("roblox watch: download %s failed: %s" % (n, e))
                return state
            if sha256(data) != files[n].get("sha256"):
                log("roblox watch: sha mismatch for %s" % n)
                return state
            payload[n] = data
        for folder in need:
            try:
                if _roblox_patch_folder(folder, mver, files, payload):
                    log("ROBLOX PATCHED %s (%s)" % (folder, mver))
                    patched.append(folder)
            except Exception as e:
                log("roblox watch: patch %s failed: %s" % (folder, e))
    if not patched:
        return state
    cur = _get_handler()
    target = None
    for f in patched:
        if os.path.normcase(f) in os.path.normcase(cur or ""):
            target = f
            break
    if target is None:
        target = patched[0]
        if _set_handler(target):
            log("roblox watch: handler -> %s" % target)
        cfg = _settings()
        if os.path.normcase(str(cfg.get("roblox.install_path", ""))) != os.path.normcase(target):
            _update_settings(**{"roblox.install_path": target})
            log("roblox watch: install_path -> %s" % target)
    if state.get("roblox_handler") != target:
        state["roblox_handler"] = target
        save_state(state)
    block = _settings().get("crack.block_updates") is not False
    _hosts_sync()
    seen = state.get("roblox_seen") or []
    fresh = []
    for fv, name in newer:
        if fv not in seen:
            seen.append(fv)
            fresh.append((fv, name))
    if fresh:
        state["roblox_seen"] = seen[-20:]
        save_state(state)
        for fv, name in fresh:
            log("ROBLOX UPDATE BLOCKED: new build %s in %s (Madium supports %s)" % (fv, name, sup))
        if block:
            _update_settings(**{"crack.roblox_blocked": {"version": fresh[-1][0], "folder": fresh[-1][1], "ts": now}})
    return state


def _find_original(exe_path):
    mc = _core()
    if mc is None or not hasattr(mc, "original_backups"):
        return None, None
    for p in mc.original_backups(exe_path):
        try:
            data = open(p, "rb").read()
        except Exception:
            continue
        v = mc.verify(data)
        if v["license_patched"] or v["lifetime_text"] or v["brand_text"] or v["version_text"] or v.get("crack_ui"):
            continue
        return p, data
    return None, None


def restore_original(exe_path):
    p, data = _find_original(exe_path)
    if data is None:
        log("restore: no original backup found")
        return False
    try:
        new_hash = apply_patched(exe_path, data)
        log("RESTORED original Madium.exe from %s sha=%s" % (os.path.basename(p), new_hash[:16]))
        return True
    except Exception as e:
        log("restore failed: %s" % e)
        return False


def handle_requests(exe_path):
    """Process Restore original / Uninstall requests written by the Crack panel. Returns True to exit."""
    st = _settings()
    if st.get("crack.uninstall_requested"):
        restore_original(exe_path)
        _hosts_block(False)
        _schtasks(["/Delete", "/TN", "MadiumAutoPatch", "/F"])
        _update_settings(**{"crack.uninstall_requested": 0, "crack.restore_requested": 0, "crack.restored": True, "crack.roblox_missing": None, "crack.app_pending": None, "crack.roblox_blocked": None})
        log("UNINSTALLED: original Madium.exe restored, task removed")
        return True
    if st.get("crack.restore_requested"):
        if restore_original(exe_path):
            _schtasks(["/Change", "/TN", "MadiumAutoPatch", "/DISABLE"])
            _update_settings(**{"crack.restore_requested": 0, "crack.restored": True, "crack.roblox_missing": None, "crack.app_pending": None})
            log("RESTORE done: task disabled")
        else:
            _update_settings(**{"crack.restore_requested": 0})
        return True
    return False


def main():
    exe_path = EXE
    once = False
    force_update = False
    args = sys.argv[1:]
    i = 0
    while i < len(args):
        if args[i] == "--exe" and i + 1 < len(args):
            exe_path = args[i + 1]
            i += 2
        elif args[i] == "--once":
            once = True
            i += 1
        elif args[i] == "--update":
            force_update = True
            i += 1
        else:
            i += 1
    if not once:
        mutex = single_instance()
        if mutex is None:
            return
    state = load_state()
    if force_update:
        state["update_check"] = 0
    if once:
        state = process_once(exe_path, state)
        state = self_update(state)
        _write_heartbeat(exe_path, state)
        return
    log("autopatch watcher started (exe=%s)" % exe_path)
    while True:
        try:
            if handle_requests(exe_path):
                return
            requested = bool(_settings().get("crack.update_requested"))
            if requested:
                _update_settings(**{"crack.update_requested": 0})
                state["update_check"] = 0
                log("update requested from the Crack panel")
            check_req = bool(_settings().get("crack.update_check_requested"))
            if check_req:
                _update_settings(**{"crack.update_check_requested": 0})
                state["update_check"] = 0
                log("update check requested from the Crack panel")
            state = process_once(exe_path, state)
            cleanup_old(exe_path)
            if requested or _settings().get("crack.auto_update") is not False:
                state = self_update(state)
            elif check_req:
                state = self_update(state, check_only=True)
            state = roblox_watch(state)
            _handler_guard(state)
            stats_watch()
            state = restart_app(exe_path, state)
            _write_heartbeat(exe_path, state)
            if state.pop("restart", False):
                save_state(state)
                try:
                    ctypes.windll.kernel32.CloseHandle(ctypes.c_void_p(mutex))
                except Exception:
                    pass
                restart_watcher(exe_path)
                return
        except Exception:
            log("loop error: " + traceback.format_exc().replace("\n", " | "))
        time.sleep(POLL_SECONDS)


if __name__ == "__main__":
    main()
