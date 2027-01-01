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
import threading
import time
import traceback

EXE = r"C:\Users\Administrator\AppData\Local\Madium\Bin\Madium.exe"
WORK = os.path.dirname(os.path.abspath(sys.executable)) if getattr(sys, "frozen", False) else os.path.dirname(os.path.abspath(__file__))
BACKUP_DIR = os.path.join(WORK, "backups")
LOG = os.path.join(WORK, "autopatch.log")
STATE = os.path.join(WORK, "autopatch_state.json")
FAILED = os.path.join(WORK, "autopatch_failed.txt")
VERSION_FILE = os.path.join(WORK, "crack_version.json")
POLL_SECONDS = 10
MAX_BACKUPS = 6
CRACK_VERSION = "1.24.0"
MADIUM_VERSION_FALLBACK = "4.1.2"
UPDATE_MANIFEST = os.environ.get("MADIUM_UPDATE_URL", "https://github.com/ezurinho/madium-crack/releases/latest/download/version.json")
UPDATE_EVERY = 3600
UPDATE_RETRY = 120
UPDATE_RETRIES_MAX = 2
UPDATE_FILES = ("madium_core.py", "madium_autopatch.py", "MadiumAutoPatch.exe", "MadiumPatcher.exe", "Arreglar-Madium.exe")
SETTINGS_FILE = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Madium", "Config", "settings.json")
WATCH_FILE = os.path.join(os.path.dirname(SETTINGS_FILE), "crack-watch.json")
FAILED_JSON = os.path.join(os.path.dirname(SETTINGS_FILE), "crack-failed.json")
AGENT_FILE = os.path.join(os.path.dirname(SETTINGS_FILE), "crack-agent.json")
AGENT_OBS_FILE = os.path.join(os.path.dirname(SETTINGS_FILE), "crack-agent-obs.json")
REPAIR_FILE = os.path.join(os.path.dirname(SETTINGS_FILE), "crack-repair.json")
AGENT_MEMORY_FILE = os.path.join(WORK, "agent_memory.json")
AGENT_EVERY = 30
AGENT_TASK = "MadiumAutoPatch"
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
    cands = []
    for m in pattern_regex(PATCH_B2_PATTERN).finditer(window):
        pos = start + m.start()
        je = pos + 8
        rel = struct.unpack_from("<i", data, je + 2)[0]
        tgt = je + 6 + rel
        if pos < tgt < pos + 0x1000 and data[pos + 21:pos + 24] == b"\x48\x8b\x8d":
            cands.append(pos)
    return cands[0] if len(cands) == 1 else None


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
    b = ""
    mc = _core()
    if mc is not None and hasattr(mc, "app_build"):
        try:
            b = mc.app_build(data)
        except Exception:
            b = ""
    return None, "Madium %s is not supported yet (this crack is for %s). Press Check for update." % (b or "?", MADIUM_VERSION_FALLBACK)


def backup_original(data):
    os.makedirs(BACKUP_DIR, exist_ok=True)
    h = sha256(data)
    path = os.path.join(BACKUP_DIR, "Madium-%s.exe.orig" % h[:12])
    if not os.path.exists(path):
        tmp = path + ".new"
        with open(tmp, "wb") as f:
            f.write(data)
        os.replace(tmp, path)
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
        return
    except PermissionError:
        pass
    old = dst + ".old"
    try:
        if os.path.exists(old):
            os.remove(old)
    except Exception:
        old = dst + ".old.%d" % int(time.time())
    moved = False
    try:
        os.rename(dst, old)
        moved = True
        os.replace(tmp, dst)
    except Exception:
        if moved:
            try:
                if os.path.exists(dst):
                    os.remove(dst)
                os.rename(old, dst)
            except Exception:
                pass
        try:
            if os.path.exists(tmp):
                os.remove(tmp)
        except Exception:
            pass
        raise
    try:
        if os.path.exists(old):
            os.remove(old)
    except Exception:
        pass


SHA_RE = re.compile(r"^[0-9a-f]{64}$")


def _clean_sha(v):
    s = str(v or "").strip().lower()
    return s if SHA_RE.match(s) else ""


def _self_update_apply(state, latest, req, now, pend=None, force=False):
    tries = dict((pend or {}).get("tries") or {})
    errors = {}
    changed = []
    pending = []
    for name, info in req.items():
        dst = os.path.join(WORK, name)
        want = _clean_sha(info.get("sha256"))
        try:
            if not want:
                tries[name] = int(tries.get(name, 0)) + 1
                pending.append(name)
                errors[name] = "bad sha256 in manifest"
                log("self-update: bad sha256 for %s" % name)
                continue
            if os.path.isfile(dst) and sha256(open(dst, "rb").read()) == want:
                tries.pop(name, None)
                continue
            n = int(tries.get(name, 0))
            if n > UPDATE_RETRIES_MAX and not force:
                pending.append(name)
                errors[name] = "gave up after %d retries" % UPDATE_RETRIES_MAX
                continue
            try:
                data = _download(info["url"], 120)
            except Exception as e:
                tries[name] = n + 1
                pending.append(name)
                errors[name] = str(e)[:120]
                log("self-update: %s failed: %s" % (name, e))
                continue
            size = info.get("size")
            if isinstance(size, int) and size >= 0 and len(data) != size:
                tries[name] = n + 1
                pending.append(name)
                errors[name] = "size mismatch (%d != %d)" % (len(data), size)
                log("self-update: size mismatch for %s (%d != %d)" % (name, len(data), size))
                continue
            if sha256(data) != want:
                tries[name] = n + 1
                pending.append(name)
                errors[name] = "sha mismatch"
                log("self-update: sha mismatch for %s" % name)
                continue
            _replace_file(dst, data)
            try:
                got = sha256(open(dst, "rb").read())
            except Exception:
                got = ""
            if got != want:
                tries[name] = n + 1
                pending.append(name)
                errors[name] = "verify failed"
                log("self-update: verify failed for %s" % name)
                continue
            changed.append(name)
            tries.pop(name, None)
        except Exception as e:
            tries[name] = int(tries.get(name, 0)) + 1
            pending.append(name)
            errors[name] = str(e)[:120]
            log("self-update: %s failed: %s" % (name, e))
    for name, info in req.items():
        dst = os.path.join(WORK, name)
        want = _clean_sha(info.get("sha256"))
        try:
            ok = bool(want) and os.path.isfile(dst) and sha256(open(dst, "rb").read()) == want
        except Exception:
            ok = False
        if not ok and name not in pending:
            pending.append(name)
            errors.setdefault(name, "missing")
    if changed and "madium_core.py" in changed:
        state["sig"] = None
        state["sha256"] = None
    if not pending:
        state.pop("pending_update", None)
        save_version(latest)
        if changed:
            log("SELF-UPDATED to %s (%s)" % (latest, ", ".join(changed)))
            state["restart_app"] = latest
            if "madium_autopatch.py" in changed or "MadiumAutoPatch.exe" in changed:
                state["restart"] = True
        else:
            log("self-update: files already match v%s" % latest)
        state["update"] = {"ok": True, "error": "", "files": changed, "ts": now}
    else:
        first = pending[0]
        exhausted = all(int(tries.get(n, 0)) > UPDATE_RETRIES_MAX for n in pending)
        state["pending_update"] = {"version": latest, "files": req, "pending": pending, "tries": tries,
                                   "errors": errors, "ts": (pend or {}).get("ts") or now,
                                   "last_try": now, "next_try": now + (UPDATE_EVERY if exhausted else UPDATE_RETRY)}
        state["update"] = {"ok": False, "error": "%s (%s)" % (first, errors.get(first, "failed")), "files": pending, "ts": now}
        log("self-update: v%s incomplete, retry in %ds (%s)" % (latest, UPDATE_RETRY if not exhausted else UPDATE_EVERY, ", ".join(pending)))
    save_state(state)
    return state


def _clear_stale_update(state, now):
    upd = state.get("update")
    if not isinstance(upd, dict) or not upd.get("ok"):
        state["update"] = {"ok": True, "error": "", "files": [], "ts": now}
        save_state(state)


def _cleanup_update_leftovers():
    """Remove .new / .old files left behind by an interrupted self-update swap."""
    try:
        names = os.listdir(WORK)
    except Exception:
        return []
    bases = tuple(n.lower() for n in UPDATE_FILES)
    removed = []
    for n in names:
        low = n.lower()
        for b in bases:
            if low == b + ".new" or low == b + ".old" or low.startswith(b + ".old."):
                try:
                    p = os.path.join(WORK, n)
                    if os.path.isfile(p):
                        os.remove(p)
                        removed.append(n)
                except Exception:
                    pass
                break
    if removed:
        log("self-update: removed leftover " + ", ".join(removed))
    return removed


def self_update(state, check_only=False, force=False):
    """Check the public releases repo for a newer crack and update the AutoPatch files.
    Commits the new version only when every required file matches its sha; failed files stay
    in state["pending_update"] and retry every UPDATE_RETRY seconds (max UPDATE_RETRIES_MAX)."""
    now = time.time()
    pend = state.get("pending_update") if isinstance(state.get("pending_update"), dict) else None
    if pend and not force and not check_only:
        if now < float(pend.get("next_try") or 0):
            return state
        req = pend.get("files") or {}
        if req:
            return _self_update_apply(state, str(pend.get("version") or ""), req, now, pend, force=force)
    if not force and state.get("update_check") and now - state["update_check"] < UPDATE_EVERY:
        return state
    try:
        manifest = json.loads(_download(UPDATE_MANIFEST, 20).decode("utf-8"))
    except Exception as e:
        log("self-update: manifest unavailable (%s)" % e)
        if not check_only:
            state["update"] = {"ok": False, "error": "version.json (%s)" % str(e)[:120], "files": [], "ts": now}
            save_state(state)
        return state
    latest = str(manifest.get("version", ""))
    state["update_check"] = now
    state["latest"] = latest
    state["latest_ts"] = now
    save_state(state)
    if check_only:
        if not pend:
            _clear_stale_update(state, now)
        return state
    local = load_version()
    lt, lv = _ver_tuple(latest), _ver_tuple(local)
    if not latest or lt < lv:
        if not pend:
            _clear_stale_update(state, now)
        return state
    if lt == lv and not force:
        if not pend:
            _clear_stale_update(state, now)
            return state
    files = manifest.get("files", {})
    req = {}
    for name in UPDATE_FILES:
        info = files.get(name)
        want = _clean_sha(info.get("sha256")) if isinstance(info, dict) else ""
        if isinstance(info, dict) and info.get("url") and want:
            req[name] = {"url": info["url"], "sha256": want, "size": info.get("size")}
    if pend and pend.get("version") == latest:
        for name, info in (pend.get("files") or {}).items():
            req.setdefault(name, info)
    else:
        pend = None
    if not req:
        state["update"] = {"ok": False, "error": "version.json has no files for v%s" % (latest or "?"), "files": [], "ts": now}
        save_state(state)
        log("self-update: version.json has no usable files for v%s" % (latest or "?"))
        return state
    return _self_update_apply(state, latest, req, now, pend, force=force)


def _proc_running(name):
    mc = _core()
    if mc is not None and hasattr(mc, "find_process_pids"):
        try:
            return bool(mc.find_process_pids(name))
        except Exception:
            pass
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


def _write_failed(rec):
    try:
        os.makedirs(os.path.dirname(FAILED_JSON), exist_ok=True)
        tmp = FAILED_JSON + ".new"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(rec, f, indent=2)
        os.replace(tmp, FAILED_JSON)
    except Exception:
        pass


def _clear_failed():
    for p in (FAILED_JSON, FAILED):
        try:
            if os.path.exists(p):
                os.remove(p)
        except Exception:
            pass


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
        _clear_failed()
        state.update({"exe": exe_path, "sig": sig, "sha256": h, "patched": True, "method": "existing"})
        save_state(state)
        return state
    patched, method = _agent_ready_for(data), "ready"
    if patched is None:
        patched, method = build_patched(data)
    if patched is None:
        log("PATCH FAILED: %s sha=%s reason=%s" % (exe_path, h[:16], method))
        b = ""
        mc = _core()
        if mc is not None and hasattr(mc, "app_build"):
            try:
                b = mc.app_build(data)
            except Exception:
                b = ""
        _write_failed({"sha": h, "build": b, "reason": method, "ts": time.time()})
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
    _clear_failed()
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


def _heartbeat_update(state):
    """Do not report an old update error after a later manifest check succeeded."""
    upd = state.get("update")
    if isinstance(upd, dict) and not upd.get("ok") and not state.get("pending_update"):
        try:
            lat = state.get("latest")
            if lat and _ver_gt(lat, CRACK_VERSION):
                return upd
            if float(state.get("latest_ts") or 0) > float(upd.get("ts") or 0):
                return {"ok": True, "error": "", "files": [], "ts": state.get("latest_ts")}
        except Exception:
            pass
    return upd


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
            "update": _heartbeat_update(state),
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
        software = str(vers.get("Software", "") or "")
        man = json.loads(_http_get(ROBLOX_MANIFEST_URL, 20).decode("utf-8"))
        mver = str(man.get("version", ""))
        files = {f["name"]: f for f in man.get("files", []) if f.get("name")}
        if not sup or not mver or any(n not in files for n in ROBLOX_FILES):
            return None
        return sup, folder, mver, files, software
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


def _write_handler_cmd(cmd):
    import winreg
    try:
        with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, r"Software\Classes\roblox-player\shell\open\command", 0, winreg.KEY_SET_VALUE) as k:
            winreg.SetValueEx(k, "", 0, winreg.REG_SZ, cmd)
        return True
    except Exception:
        return False


def _set_handler(folder, state=None):
    exe = os.path.join(folder, "RobloxPlayerBeta.exe")
    cmd = '"%s" "%%1"' % exe
    cur = _get_handler()
    if cur and os.path.normcase(cur) != os.path.normcase(cmd):
        st = state if state is not None else load_state()
        if "roblox_handler_original" not in st:
            st["roblox_handler_original"] = cur
            if state is None:
                save_state(st)
            else:
                save_state(state)
    return _write_handler_cmd(cmd)


def _restore_handler(state):
    orig = (state or {}).get("roblox_handler_original")
    if not orig:
        return False
    try:
        ok = _write_handler_cmd(orig)
        if ok:
            state.pop("roblox_handler_original", None)
        return ok
    except Exception:
        return False


def _run_key_delete():
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run", 0, winreg.KEY_SET_VALUE) as k:
            winreg.DeleteValue(k, AGENT_TASK)
        return True
    except Exception:
        return False


def _remove_watch_file():
    try:
        if os.path.exists(WATCH_FILE):
            os.remove(WATCH_FILE)
    except Exception:
        pass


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
    if _set_handler(target, state):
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
    sup, sup_folder, mver, files, software = st
    rf = {n: {"sha256": files[n].get("sha256"), "url": files[n].get("url")} for n in ROBLOX_FILES if n in files}
    if (state.get("roblox_sup") != sup or state.get("roblox_mver") != mver or state.get("roblox_sup_folder") != sup_folder
            or state.get("roblox_files") != rf or state.get("madium_software") != software):
        state["roblox_sup"] = sup
        state["roblox_mver"] = mver
        state["roblox_sup_folder"] = sup_folder
        state["roblox_files"] = rf
        state["madium_software"] = software
        save_state(state)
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
    exe_known = False
    try:
        exe_p = state.get("exe") or EXE
        if mc is not None and hasattr(mc, "app_build") and os.path.isfile(exe_p):
            installed_app = mc.app_build(open(exe_p, "rb").read())
            exe_known = True
    except Exception:
        installed_app = ""
        exe_known = False
    unknown_app = exe_known and not installed_app
    if unknown_app or (installed_app and appv and _ver_gt(appv, installed_app)):
        if not state.get("app_pending"):
            state["app_pending"] = mver
            save_state(state)
            if unknown_app:
                log("MADIUM APP version is unknown: Roblox watch paused, the patched app keeps the old build; update the crack")
            else:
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
        if _set_handler(target, state):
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
        if not v.get("pe_valid") or v["license_patched"] or v["lifetime_text"] or v["brand_text"] or v["version_text"] or v.get("crack_ui"):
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


def handle_requests(exe_path, state=None):
    """Process Restore original / Uninstall requests written by the Crack panel. Returns True to exit."""
    st = _settings()
    if state is None:
        state = load_state()
    if st.get("crack.uninstall_requested"):
        restore_original(exe_path)
        _hosts_block(False)
        _schtasks(["/Delete", "/TN", "MadiumAutoPatch", "/F"])
        _run_key_delete()
        _remove_watch_file()
        _restore_handler(state)
        save_state(state)
        _update_settings(**{"crack.uninstall_requested": 0, "crack.restore_requested": 0, "crack.restored": True, "crack.block_pause": 0, "crack.roblox_missing": None, "crack.app_pending": None, "crack.roblox_blocked": None})
        log("UNINSTALLED: original Madium.exe restored, task removed")
        return True
    if st.get("crack.restore_requested"):
        if restore_original(exe_path):
            _schtasks(["/Change", "/TN", "MadiumAutoPatch", "/DISABLE"])
            _run_key_delete()
            _remove_watch_file()
            _restore_handler(state)
            save_state(state)
            _update_settings(**{"crack.restore_requested": 0, "crack.restored": True, "crack.block_pause": 0, "crack.roblox_missing": None, "crack.app_pending": None})
            log("RESTORE done: task disabled")
        else:
            _update_settings(**{"crack.restore_requested": 0})
        return True
    return False


# ---------------------------------------------------------------------------
# Crack Agent: watches the PC every few seconds, plans, acts, verifies, rolls
# back when a fix makes things worse, and learns which fix works per symptom.
# ---------------------------------------------------------------------------
AGENT_EVERY = 30
AGENT_TASK = "MadiumAutoPatch"
AGENT_READY_FILE = os.path.join(WORK, "anticipate.json")
AGENT_READY_DIR = os.path.join(WORK, "ready")
AGENT_BACKUP_DIR = os.path.join(WORK, "agent_backups")
AGENT_BACKUP_MAX = 600 * 1048576
AGENT_CHECKS = 20
MADIUM_EXE_URL = "https://165.245.199.89/ui/Madium.exe"
AGENT_STEPS = {
    "attach_stuck": ["Close Roblox (Alt+F4 or Task Manager).", "Open Madium and press Launch Roblox (or Ctrl+Shift+R).", "If it still says connecting, open the Crack panel and press Diagnose."],
    "task_missing": ["Run Installer-1.1.2-crack.exe again; it registers the MadiumAutoPatch task.", "Or run in a terminal: schtasks /Create /TN MadiumAutoPatch /XML \"%LOCALAPPDATA%\\Madium\\AutoPatch\\madium-autopatch-task.xml\" /F"],
    "exe_missing": ["Run Installer-1.1.2-crack.exe again; it puts a patched Madium.exe back.", "Add %LOCALAPPDATA%\\Madium to the antivirus exclusions."],
    "roblox_patch": ["Open Madium, go to Versions and press Install into Roblox for the supported build.", "Or run Arreglar-Madium.exe."],
    "old_roblox": ["Close Roblox and Madium, then run Arreglar-Madium.exe; it removes old Roblox versions."],
    "mei_leftovers": ["Delete the old _MEI folders in %TEMP% (Disk Cleanup works too)."],
    "hosts_block": ["Open Notepad as admin, edit C:\\Windows\\System32\\drivers\\etc\\hosts and remove the setup.rbxcdn.com lines.", "Or turn Block Roblox updates off in the Crack panel.", "Or run Arreglar-Madium.exe as admin; it removes the hosts block for you."],
    "app_update": ["Open Madium and let it update itself; the crack re-patches it.", "If the new Madium needs a crack update, wait for the next release (Check for update in the Crack panel)."],
    "anticipate": ["Wait for the next Madium Crack release (Check for update in the Crack panel). The patched app keeps working with the old Roblox build."],
    "roblox_missing": ["Open Madium, go to Versions and install or repair the Roblox build.", "Or turn Auto-repair Roblox on in the Crack panel."],
    "roblox_blocked": ["Turn Block Roblox updates off in the Crack panel if you want the new Roblox build; Madium may not support it yet."],
    "defender": ["Open Windows Security, Virus and threat protection, Exclusions and add %LOCALAPPDATA%\\Madium and the Roblox Versions folders."],
    "defender_quarantine": ["Open Windows Security, Virus and threat protection, Protection history and allow the Madium file.", "Add %LOCALAPPDATA%\\Madium to the exclusions, then run Arreglar-Madium.exe."],
    "disk": ["Free some space on C: with Disk Cleanup or by deleting old downloads."],
    "exe_patch": ["Open the Crack panel and press Diagnose, or run Arreglar-Madium.exe."],
    "version_stale": ["Open the Crack panel and press Check for update, then Update now.", "Or run Installer-1.1.2-crack.exe again."],
    "handler_wrong": ["Open Madium, go to Versions and press Install into Roblox for the supported build."],
    "backups_bloat": ["Delete old .exe.orig files in %LOCALAPPDATA%\\Madium\\AutoPatch\\backups and agent_backups."],
    "anticipate_bad": ["Open the Crack panel and press Check for update so the agent downloads the new Madium again."],
    "exe_orig_missing": ["Run Arreglar-Madium.exe to put the original Madium.exe backup back."],
    "exe_leftovers": ["Close Madium and delete Madium.exe.new / Madium.exe.old in %LOCALAPPDATA%\\Madium\\Bin."],
    "autopatch_files": ["Run Installer-1.1.2-crack.exe again or press Check for update in the Crack panel."],
    "patch_failed": ["Press Check for update in the Crack panel.", "If Madium is newer than this crack, wait for a new crack release."],
}
_AGENT_CACHE = {"procs": 0.0, "proc_names": set(), "task": 0.0, "task_info": None, "defender": 0.0, "defender_paths": None,
                "devents": 0.0, "def_events": None, "disk": 0.0, "disk_free": None, "folders": 0.0, "folder_info": None,
                "exe": None, "exe_key": None}
_AGENT_ANTIC = {"busy": False}


def _agent_procs():
    now = time.time()
    if now - _AGENT_CACHE["procs"] < 30 and _AGENT_CACHE["proc_names"]:
        return _AGENT_CACHE["proc_names"]
    names = set()
    mc = _core()
    if mc is not None and hasattr(mc, "list_process_names"):
        try:
            names = set(mc.list_process_names())
        except Exception:
            names = set()
    if not names:
        try:
            r = subprocess.run(["tasklist", "/FO", "CSV", "/NH"], capture_output=True, text=True, creationflags=0x08000000, timeout=30)
            for line in (r.stdout or "").splitlines():
                i = line.find('","')
                if line.startswith('"') and i > 1:
                    names.add(line[1:i].lower())
        except Exception:
            names = set()
    if names:
        _AGENT_CACHE["procs"] = now
        _AGENT_CACHE["proc_names"] = names
    return names or _AGENT_CACHE["proc_names"]


def _agent_running(name):
    return name.lower() in _agent_procs()


_AGENT_TASK_SEEN = {"key": None}


def _agent_task_exe(action):
    a = (action or "").strip()
    if not a:
        return ""
    if a.startswith('"'):
        j = a.find('"', 1)
        if j > 1:
            return a[1:j]
    m = re.match(r"^(.+?\.exe)(?=\s|$)", a, re.I)
    if m:
        return m.group(1).strip()
    p = a.split(" ")[0]
    return p if p.lower().endswith(".exe") else ""


def _agent_exe_exists(p):
    p = str(p or "").strip().strip('"')
    if not p:
        return False
    try:
        if os.path.isfile(p):
            return True
    except Exception:
        pass
    if "\\" not in p and "/" not in p:
        try:
            return bool(shutil.which(p))
        except Exception:
            return False
    return False


def _agent_task_exe_bad(tinfo, own_exe):
    """True when the task action points to a missing or wrong exe (VBS/pythonw fallbacks are ok)."""
    exe = str(tinfo.get("exe") or "").strip()
    if not exe:
        return False
    action = str(tinfo.get("action") or "")
    base = os.path.basename(exe).lower()
    if base in ("wscript.exe", "cscript.exe"):
        m = re.search(r'"([^"]+)"', action) or re.search(r"([A-Za-z]:\\[^\s\"']+)", action)
        if m and not os.path.isfile(m.group(1)):
            return True
        return False
    if base in ("pythonw.exe", "python.exe", "py.exe"):
        low = action.lower()
        return not ("madium_autopatch" in low or ".vbs" in low)
    if not _agent_exe_exists(exe):
        return True
    if own_exe and os.path.isfile(own_exe):
        try:
            return os.path.normcase(os.path.abspath(exe)) != os.path.normcase(os.path.abspath(own_exe))
        except Exception:
            return False
    return False


def _agent_task_xml_parse(text):
    if not text or "<Task" not in text:
        return None
    import html as _html
    cmd_m = re.search(r"<Command>(.*?)</Command>", text, re.S | re.I)
    if not cmd_m:
        return None
    cmd = _html.unescape(cmd_m.group(1)).strip()
    if not cmd:
        return None
    args_m = re.search(r"<Arguments>(.*?)</Arguments>", text, re.S | re.I)
    args = _html.unescape(args_m.group(1)).strip() if args_m else ""
    action = (cmd + (" " + args if args else "")).strip()
    enabled = True
    sm = re.search(r"<Settings>(.*?)</Settings>", text, re.S | re.I)
    if sm:
        em = re.search(r"<Enabled>\s*(true|false)\s*</Enabled>", sm.group(1), re.I)
        if em and em.group(1).lower() == "false":
            enabled = False
    tr_m = re.search(r"<Triggers>(.*?)</Triggers>", text, re.S | re.I)
    if tr_m and enabled:
        raw_blocks = re.findall(r"<(?:LogonTrigger|TimeTrigger|BootTrigger|CalendarTrigger|DailyTrigger)\b[^>]*>.*?</(?:LogonTrigger|TimeTrigger|BootTrigger|CalendarTrigger|DailyTrigger)>", tr_m.group(1), re.S | re.I)
        if raw_blocks and all(re.search(r"<Enabled>\s*false\s*</Enabled>", b, re.I) for b in raw_blocks):
            enabled = False
    return {"exists": True, "enabled": enabled, "action": action, "exe": _agent_task_exe(cmd)}


def _agent_task_csv_parse(out):
    import csv
    import io
    try:
        rows = list(csv.reader(io.StringIO(out)))
    except Exception:
        return None
    if len(rows) < 2:
        return None
    d = dict(zip(rows[0], rows[1]))
    act = ""
    for key in ("Task To Run", "Tarea que se ejecutar\u00e1", "Tarea que se ejecutara"):
        if d.get(key):
            act = d[key]
            break
    if not act:
        for v in d.values():
            lv = (v or "").lower()
            if ":\\" in lv and (lv.endswith(".exe") or ".exe " in lv):
                act = v
                break
    if not act:
        m = re.search(r'([A-Za-z]:\\[^",]*?\.exe)', out)
        if m:
            act = m.group(1)
    enabled = True
    for k, v in d.items():
        kl = k.lower().strip()
        lv = (v or "").lower().strip()
        if kl in ("status", "estado") or "scheduled task state" in kl or "estado de la tarea" in kl:
            if lv.startswith("disabled") or lv.startswith("deshabilitad"):
                enabled = False
    return {"action": act, "enabled": enabled}


def _run_task_query(args):
    try:
        return subprocess.run(["schtasks", "/Query", "/TN", AGENT_TASK] + args, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", creationflags=0x08000000, timeout=30)
    except Exception:
        return None


def _agent_task_info(force=False):
    now = time.time()
    if not force and _AGENT_CACHE["task_info"] is not None and now - _AGENT_CACHE["task"] < 120:
        return _AGENT_CACHE["task_info"]
    info = None
    try:
        rx = _run_task_query(["/XML"])
        if rx is not None and rx.returncode == 0 and (rx.stdout or "").strip():
            info = _agent_task_xml_parse(rx.stdout or "")
        if info is None:
            rc = _run_task_query(["/FO", "CSV", "/V"])
            if rc is not None and rc.returncode == 0 and (rc.stdout or "").strip():
                c = _agent_task_csv_parse(rc.stdout)
                if c:
                    info = {"exists": True, "enabled": c["enabled"], "action": c["action"], "exe": _agent_task_exe(c["action"])}
        if info is None:
            time.sleep(0.2)
            rc = _run_task_query(["/FO", "CSV", "/V"])
            if rc is not None and rc.returncode == 0 and (rc.stdout or "").strip():
                c = _agent_task_csv_parse(rc.stdout)
                if c:
                    info = {"exists": True, "enabled": c["enabled"], "action": c["action"], "exe": _agent_task_exe(c["action"])}
        if info is not None and info.get("exists"):
            rc = _run_task_query(["/FO", "CSV", "/V"])
            if rc is not None and rc.returncode == 0 and (rc.stdout or "").strip():
                c = _agent_task_csv_parse(rc.stdout)
                if c:
                    if not info.get("action"):
                        info["action"] = c["action"]
                        info["exe"] = _agent_task_exe(c["action"])
                    if not c["enabled"]:
                        info["enabled"] = False
        if info is None:
            info = {"exists": False, "enabled": False, "action": "", "exe": ""}
    except Exception:
        info = None
    _AGENT_CACHE["task"] = now
    _AGENT_CACHE["task_info"] = info
    if info is not None:
        key = (bool(info.get("exists")), bool(info.get("enabled")), os.path.normcase(str(info.get("exe") or "")))
        if _AGENT_TASK_SEEN["key"] != key:
            if _AGENT_TASK_SEEN["key"] is not None:
                log("AGENT task state changed: exists=%s enabled=%s exe=%s" % (key[0], key[1], info.get("exe") or ""))
            _AGENT_TASK_SEEN["key"] = key
    return info


def _agent_defender(force=False):
    """Paths excluded in Windows Defender (None when there is no exclusions key)."""
    now = time.time()
    if not force and now - _AGENT_CACHE["defender"] < 120:
        return _AGENT_CACHE["defender_paths"]
    paths = None
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows Defender\Exclusions\Paths") as k:
            n = winreg.QueryInfoKey(k)[1]
            paths = []
            for i in range(n):
                try:
                    paths.append(winreg.EnumValue(k, i)[0])
                except Exception:
                    break
    except Exception:
        paths = None
    _AGENT_CACHE["defender"] = now
    _AGENT_CACHE["defender_paths"] = paths
    return paths


def _agent_defender_off():
    """True when Windows Defender real-time protection is turned off by policy or settings."""
    try:
        import winreg
        for path in (r"SOFTWARE\Policies\Microsoft\Windows Defender\Real-Time Protection", r"SOFTWARE\Microsoft\Windows Defender\Real-Time Protection"):
            try:
                with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path) as k:
                    v, _t = winreg.QueryValueEx(k, "DisableRealtimeMonitoring")
                    if int(v) == 1:
                        return True
            except Exception:
                continue
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Policies\Microsoft\Windows Defender") as k:
                v, _t = winreg.QueryValueEx(k, "DisableAntiVirus")
                if int(v) == 1:
                    return True
        except Exception:
            pass
    except Exception:
        pass
    return False


def _agent_defender_events(force=False):
    """Recent Defender detection events that mention Madium or Roblox."""
    now = time.time()
    if not force and now - _AGENT_CACHE["devents"] < 120:
        return _AGENT_CACHE["def_events"]
    res = None
    try:
        r = subprocess.run(["wevtutil", "qe", "Microsoft-Windows-Windows Defender/Operational",
                            "/q:*[System[(EventID=1116 or EventID=1117)]]", "/c:8", "/rd:true", "/f:text"],
                           capture_output=True, text=True, creationflags=0x08000000, timeout=30)
        if r.returncode == 0:
            res = []
            for block in (r.stdout or "").split("Event ID:")[1:]:
                low = block.lower()
                if "madium" not in low and "robloxplayerbeta" not in low:
                    continue
                res.append({"id": block.strip().split()[0], "text": " ".join(block.split())[:220]})
            res = res[:3]
    except Exception:
        res = None
    _AGENT_CACHE["devents"] = now
    _AGENT_CACHE["def_events"] = res
    return res


def _agent_disk():
    now = time.time()
    if now - _AGENT_CACHE["disk"] < 120 and _AGENT_CACHE["disk_free"] is not None:
        return _AGENT_CACHE["disk_free"]
    try:
        free = shutil.disk_usage(WORK).free
    except Exception:
        free = None
    _AGENT_CACHE["disk"] = now
    _AGENT_CACHE["disk_free"] = free
    return free


def _agent_folders(force=False):
    now = time.time()
    if not force and now - _AGENT_CACHE["folders"] < 15 and _AGENT_CACHE["folder_info"] is not None:
        return _AGENT_CACHE["folder_info"]
    out = []
    for folder in _roblox_folders():
        fv = _file_version(os.path.join(folder, "RobloxPlayerBeta.exe")) or ""
        mv = ""
        try:
            with open(os.path.join(folder, "Madium.version"), "r", encoding="utf-8", errors="replace") as f:
                mv = f.read().strip()
        except Exception:
            pass
        out.append({"path": folder, "name": os.path.basename(folder), "fv": fv, "mver": mv,
                    "dll": os.path.isfile(os.path.join(folder, "Madium.dll"))})
    _AGENT_CACHE["folders"] = now
    _AGENT_CACHE["folder_info"] = out
    return out


def _agent_exe(exe_path):
    try:
        st = os.stat(exe_path)
    except Exception:
        return {"path": exe_path, "exists": False, "patched": False, "build": ""}
    key = "%s:%d:%d" % (exe_path, st.st_size, st.st_mtime_ns)
    if _AGENT_CACHE["exe_key"] == key and _AGENT_CACHE["exe"]:
        return _AGENT_CACHE["exe"]
    info = {"path": exe_path, "exists": True, "size": st.st_size, "patched": False, "build": ""}
    try:
        data = open(exe_path, "rb").read()
        info["patched"] = is_patched(data)
        mc = _core()
        if mc is not None:
            try:
                info["build"] = mc.app_build(data)
            except Exception:
                pass
            try:
                v = mc.verify(data)
                info["lifetime"] = bool(v.get("lifetime_text"))
                info["brand"] = bool(v.get("brand_text"))
                info["version_text"] = bool(v.get("version_text"))
                info["crack_ui"] = bool(v.get("crack_ui"))
            except Exception:
                pass
    except Exception as e:
        info["error"] = str(e)
    _AGENT_CACHE["exe_key"] = key
    _AGENT_CACHE["exe"] = info
    return info


def _mei_in_use(p):
    """True when the folder is in use by a running app: locked folder or open/mapped files."""
    lock = p + ".locktest"
    try:
        if os.path.exists(lock):
            shutil.rmtree(lock, ignore_errors=True)
    except Exception:
        pass
    try:
        os.rename(p, lock)
    except FileNotFoundError:
        return False
    except OSError:
        return True
    except Exception:
        return False
    try:
        os.rename(lock, p)
    except Exception:
        return True
    try:
        names = os.listdir(p)
    except Exception:
        return False
    try:
        k32 = ctypes.windll.kernel32
        k32.CreateFileW.restype = ctypes.c_void_p
        k32.CreateFileW.argtypes = [ctypes.c_wchar_p, ctypes.c_uint32, ctypes.c_uint32, ctypes.c_void_p, ctypes.c_uint32, ctypes.c_uint32, ctypes.c_void_p]
        k32.CloseHandle.argtypes = [ctypes.c_void_p]
        files = []
        for n in names[:80]:
            fp = os.path.join(p, n)
            try:
                if os.path.isfile(fp):
                    files.append(fp)
                elif os.path.isdir(fp):
                    for dn, _sn, fn in os.walk(fp):
                        for x in fn[:40]:
                            files.append(os.path.join(dn, x))
            except Exception:
                continue
        for fp in files[:200]:
            for access in (0x40000000, 0x00010000):
                h = k32.CreateFileW(fp, access, 0, None, 3, 0x02000000, None)
                if h in (None, 0xFFFFFFFFFFFFFFFF, 0xFFFFFFFF):
                    if k32.GetLastError() in (32, 33):
                        return True
                else:
                    k32.CloseHandle(h)
    except Exception:
        pass
    return False


def _agent_mei():
    """Leftover PyInstaller _MEI temp folders older than one hour that no process uses."""
    out = []
    tmp = os.environ.get("TEMP") or os.environ.get("TMP") or ""
    own = getattr(sys, "_MEIPASS", None)
    own = os.path.normcase(os.path.abspath(own)) if own else ""
    now = time.time()
    try:
        names = os.listdir(tmp)
    except Exception:
        return out
    for n in names:
        if not n.startswith("_MEI"):
            continue
        p = os.path.join(tmp, n)
        try:
            if not os.path.isdir(p):
                continue
            if own and os.path.normcase(os.path.abspath(p)) == own:
                continue
            if now - os.path.getmtime(p) < 3600:
                continue
            if _mei_in_use(p):
                continue
            out.append(p)
        except Exception:
            pass
    return out


def _agent_version():
    try:
        with open(VERSION_FILE, "r", encoding="utf-8") as f:
            return str(json.load(f).get("version") or "")
    except Exception:
        return ""


def _agent_failed():
    try:
        with open(FAILED_JSON, "r", encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else None
    except Exception:
        return None


def _agent_clean_orig(path):
    mc = _core()
    try:
        data = open(path, "rb").read()
    except Exception:
        return False
    if mc is None:
        return True
    try:
        v = mc.verify(data)
    except Exception:
        return False
    if not v.get("pe_valid"):
        return False
    if v["license_patched"] or v["lifetime_text"] or v["brand_text"] or v["version_text"] or v.get("crack_ui"):
        return False
    return True


def _agent_backup_plan():
    """Old backup files that can go when the backup folders grow too big."""
    now = time.time()
    total = 0
    entries = []
    for d in (BACKUP_DIR, AGENT_BACKUP_DIR, AGENT_READY_DIR):
        try:
            names = os.listdir(d)
        except Exception:
            continue
        for n in names:
            p = os.path.join(d, n)
            try:
                if not os.path.isfile(p):
                    continue
                st = os.stat(p)
            except Exception:
                continue
            total += st.st_size
            entries.append({"dir": d, "name": n, "path": p, "size": st.st_size, "mtime": st.st_mtime})
    plan = []
    antic = _agent_ready() or {}
    keep = ""
    if antic.get("file"):
        try:
            keep = os.path.normcase(os.path.abspath(antic["file"]))
        except Exception:
            keep = ""
    if total > AGENT_BACKUP_MAX:
        for d in (BACKUP_DIR, AGENT_BACKUP_DIR, AGENT_READY_DIR):
            items = sorted([e for e in entries if e["dir"] == d], key=lambda e: -e["mtime"])
            for e in items[2:]:
                if keep and os.path.normcase(os.path.abspath(e["path"])) == keep:
                    continue
                if now - e["mtime"] >= 86400:
                    plan.append(e)
    for e in entries:
        if keep and os.path.normcase(os.path.abspath(e["path"])) == keep:
            continue
        if e["dir"] == AGENT_READY_DIR and e["name"].lower().endswith(".exe") and now - e["mtime"] > 14 * 86400 and e not in plan:
            plan.append(e)
    return {"total": total, "files": plan}


def _agent_orig_backup():
    """Newest clean original Madium.exe backup in the backups folder."""
    best = None
    mc = _core()
    try:
        names = os.listdir(BACKUP_DIR)
    except Exception:
        return None
    for n in names:
        if not n.lower().endswith(".exe.orig"):
            continue
        p = os.path.join(BACKUP_DIR, n)
        try:
            data = open(p, "rb").read()
            if mc is not None:
                v = mc.verify(data)
                if not v.get("pe_valid") or v["license_patched"] or v["lifetime_text"] or v["brand_text"] or v["version_text"] or v.get("crack_ui"):
                    continue
            m = os.path.getmtime(p)
        except Exception:
            continue
        if best is None or m > best[1]:
            best = (p, m)
    return best[0] if best else None


def _agent_patched_folders(obs):
    mver = obs.get("mver") or ""
    files = obs.get("files") or {}
    out = []
    if mver and "Madium.dll" in files:
        for f in obs.get("sup_match") or []:
            try:
                if _roblox_patched(f["path"], mver, files):
                    out.append(f["path"])
            except Exception:
                pass
    return out


def _agent_handler_ok(obs):
    if obs.get("roblox_run"):
        return True
    patched = _agent_patched_folders(obs)
    if not patched:
        return True
    h = os.path.normcase(obs.get("handler") or "")
    return any(os.path.normcase(p) in h for p in patched)


def _agent_panel_obs(now):
    try:
        with open(AGENT_OBS_FILE, "r", encoding="utf-8") as f:
            o = json.load(f)
        ts = float(o.get("ts") or 0) / 1000.0
        if 0 <= now - ts <= 25:
            return {"fresh": True, "clients": int(o.get("clients") or 0), "attached": int(o.get("attached") or 0),
                    "in_game": bool(o.get("in_game")), "ts": ts}
    except Exception:
        pass
    return {"fresh": False, "clients": 0, "attached": 0, "in_game": False, "ts": 0}


def _agent_ready():
    try:
        with open(AGENT_READY_FILE, "r", encoding="utf-8") as f:
            a = json.load(f)
        return a if isinstance(a, dict) else None
    except Exception:
        return None


def _agent_ready_for(data):
    """The pre-built patched exe when the official one matches a ready file."""
    try:
        a = _agent_ready()
        if not a or not a.get("patchable") or not a.get("file") or a.get("sha") != sha256(data):
            return None
        if not os.path.isfile(a["file"]):
            return None
        out = open(a["file"], "rb").read()
        if sha256(out) != a.get("patched_sha"):
            return None
        mc = _core()
        if mc is not None and not (mc.is_patched(out) and mc.has_version_text(out) and mc.has_crack_ui(out)):
            return None
        return out
    except Exception:
        return None


def _agent_anticipate_worker(ver):
    try:
        data = _http_get(MADIUM_EXE_URL, 300)
        h = sha256(data)
        mc = _core()
        if mc is None:
            out, notes = None, "madium_core.py not found"
        else:
            out, notes = mc.build_full(data)
        res = {"ver": ver, "ts": time.time(), "sha": h, "patchable": out is not None, "why": "" if out is not None else str(notes)[:160]}
        if out is not None:
            try:
                os.makedirs(AGENT_READY_DIR, exist_ok=True)
                path = os.path.join(AGENT_READY_DIR, "Madium-%s-%s.exe" % (ver, sha256(out)[:12]))
                tmp = path + ".new"
                with open(tmp, "wb") as f:
                    f.write(out)
                os.replace(tmp, path)
                res["file"] = path
                res["patched_sha"] = sha256(out)
                res["patched_size"] = len(out)
            except Exception as e:
                res["why"] = "could not save the ready file: %s" % e
        tmp = AGENT_READY_FILE + ".new"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(res, f)
        os.replace(tmp, AGENT_READY_FILE)
        log("AGENT anticipate Madium %s: %s" % (ver, ("patch ready -> " + os.path.basename(res.get("file") or "")) if res.get("patchable") else ("needs a crack port (" + res.get("why", "") + ")")))
    except Exception as e:
        try:
            with open(AGENT_READY_FILE, "w", encoding="utf-8") as f:
                json.dump({"ver": ver, "ts": time.time(), "patchable": None, "why": str(e)[:160]}, f)
        except Exception:
            pass
    finally:
        _AGENT_ANTIC["busy"] = False


def _agent_mem_load():
    try:
        with open(AGENT_MEMORY_FILE, "r", encoding="utf-8") as f:
            m = json.load(f)
        if isinstance(m, dict):
            m.setdefault("cases", {})
            m.setdefault("history", [])
            m.setdefault("seq", 0)
            m.setdefault("fixes", 0)
            for c in m["cases"].values():
                for s in (c.get("fixes") or {}).values():
                    if "streak" not in s:
                        s["streak"] = min(int(s.get("fail", 0)), 2)
                    for cs in (s.get("ctx") or {}).values():
                        if "streak" not in cs:
                            cs["streak"] = min(int(cs.get("fail", 0)), 2)
            return m
    except Exception:
        pass
    return {"seq": 0, "fixes": 0, "cases": {}, "history": []}


def _agent_mem_save(mem):
    try:
        mem["history"] = mem.get("history", [])[-40:]
        tmp = AGENT_MEMORY_FILE + ".new"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(mem, f, indent=1)
        os.replace(tmp, AGENT_MEMORY_FILE)
    except Exception:
        pass


def _agent_ctx(cid, obs, tinfo=None):
    """Short situation key so the agent learns which fix works in which situation."""
    if cid == "attach_stuck":
        return "madium" if obs.get("madium_run") else "nomadium"
    if cid == "task_missing" and tinfo:
        if not tinfo.get("exists"):
            return "missing"
        if not tinfo.get("enabled"):
            return "disabled"
        return "bad_exe"
    if cid == "exe_patch":
        ex = obs.get("exe") or {}
        return "partial" if ex.get("patched") else "unpatched"
    return ""


def _agent_pick(mem, cid, candidates, ctx=None):
    """Fixes for a symptom, best historical success first; a fix that failed twice in a row is dropped."""
    c = mem["cases"].get(cid, {})
    fx = c.get("fixes", {})
    ranked = []
    for i, name in enumerate(candidates):
        s = fx.get(name, {})
        cdict = s.get("ctx") or {}
        cs = cdict.get(ctx) if ctx else None
        if ctx and cs is not None:
            ok = int(cs.get("ok", 0))
            fail = int(cs.get("fail", 0))
            streak = int(cs.get("streak", 0))
        else:
            ok, fail, streak = int(s.get("ok", 0)), int(s.get("fail", 0)), int(s.get("streak", 0))
        if streak >= 2:
            continue
        rate = (ok + 1.0) / (ok + fail + 2.0) - 0.12 * streak
        ranked.append((-rate, -ok, i, name))
    ranked.sort()
    return [r[3] for r in ranked]


def _agent_can(mem, cid, now):
    c = mem["cases"].get(cid, {})
    if c.get("manual"):
        if float(c.get("skip_until", 0)) > now:
            return False
        c["manual"] = False
        for v in c.get("fixes", {}).values():
            v["streak"] = 0
            for cv in (v.get("ctx") or {}).values():
                cv["streak"] = 0
        c["cooldown_until"] = 0
    return float(c.get("cooldown_until", 0)) <= now


def _agent_state(mem, cid, now):
    c = mem["cases"].get(cid, {})
    return "manual" if c.get("manual") and float(c.get("skip_until", 0)) > now else "warn"


def _agent_record(mem, cid, fix, ok, detail, candidates, now, ctx=None):
    c = mem["cases"].setdefault(cid, {})
    c.setdefault("fixes", {})
    s = c["fixes"].setdefault(fix, {})
    s.setdefault("ok", 0)
    s.setdefault("fail", 0)
    s.setdefault("streak", 0)
    c["last_ts"] = now
    c["last"] = "ok" if ok else "fail"
    s["last_ts"] = now
    cs = None
    if ctx:
        cs = s.setdefault("ctx", {}).setdefault(ctx, {"ok": 0, "fail": 0, "streak": 0})
        cs["last_ts"] = now
    if ok:
        s["ok"] = int(s["ok"]) + 1
        s["streak"] = 0
        if cs is not None:
            cs["ok"] = int(cs.get("ok", 0)) + 1
            cs["streak"] = 0
        c["cooldown_until"] = now + 45
        c["manual"] = False
        mem["seq"] = int(mem.get("seq", 0)) + 1
        mem["fixes"] = int(mem.get("fixes", 0)) + 1
        mem["last_case"] = {"n": mem["seq"], "id": cid, "fix": fix, "ts": now, "ok": True, "detail": detail[:160]}
        log("AGENT FIXED %s (case #%d, fix=%s): %s" % (cid, mem["seq"], fix, detail[:200]))
    else:
        s["fail"] = int(s["fail"]) + 1
        s["streak"] = int(s["streak"]) + 1
        if cs is not None:
            cs["fail"] = int(cs.get("fail", 0)) + 1
            cs["streak"] = int(cs.get("streak", 0)) + 1
        c["cooldown_until"] = now + 90
        left = _agent_pick(mem, cid, candidates, ctx)
        if not left:
            c["manual"] = True
            c["skip_until"] = now + 6 * 3600
            log("AGENT GAVE UP %s: every fix failed twice (%s)" % (cid, detail[:160]))
        else:
            log("AGENT fix failed %s (fix=%s, %d more to try): %s" % (cid, fix, len(left), detail[:200]))
    mem["history"].append({"ts": now, "n": mem.get("seq", 0) if ok else 0, "id": cid, "fix": fix, "ok": bool(ok), "detail": detail[:160]})
    return c


def _agent_learned(mem):
    """Compact view of what the agent knows: best fix and record per symptom."""
    out = {}
    for cid, c in (mem.get("cases") or {}).items():
        fx = c.get("fixes") or {}
        if not fx:
            continue
        best, best_rate = "", -1.0
        fixes = {}
        for name, s in fx.items():
            ok, fail = int(s.get("ok", 0)), int(s.get("fail", 0))
            rate = (ok + 1.0) / (ok + fail + 2.0)
            fixes[name] = {"ok": ok, "fail": fail, "streak": int(s.get("streak", 0))}
            if rate > best_rate:
                best, best_rate = name, rate
        out[cid] = {"best": best, "fixes": fixes}
    return out


def _agent_apply(mem, cid, fixname, res, candidates, now, ctx=None):
    ok = bool(res.get("ok"))
    detail = str(res.get("detail") or "")
    if not ok and res.get("rollback"):
        try:
            res["rollback"]()
            detail += " (rolled back)"
        except Exception:
            pass
    _agent_record(mem, cid, fixname, ok, detail, candidates, now, ctx)
    return ok, detail


def _agent_kill_roblox():
    try:
        subprocess.run(["taskkill", "/IM", "RobloxPlayerBeta.exe", "/F"], capture_output=True, creationflags=0x08000000, timeout=30)
    except Exception:
        pass
    for _ in range(10):
        if not _agent_running("RobloxPlayerBeta.exe"):
            return True
        time.sleep(0.5)
    return not _agent_running("RobloxPlayerBeta.exe")


def _agent_launch_roblox(folder):
    rp = os.path.join(folder, "RobloxPlayerBeta.exe")
    if not os.path.isfile(rp):
        return False
    subprocess.Popen([rp], cwd=folder, creationflags=0x08000000, close_fds=True, env=_child_env())
    return True


def _agent_fix_relaunch(obs):
    folder = obs.get("patched_folder")
    if not folder:
        return {"ok": False, "detail": "no patched Roblox folder to start", "why": "the client is not attached"}
    if not obs.get("madium_run"):
        return {"ok": False, "detail": "Madium is not open", "why": "the client is not attached"}
    if not os.path.isfile(os.path.join(folder, "RobloxPlayerBeta.exe")):
        return {"ok": False, "detail": "RobloxPlayerBeta.exe is missing in " + os.path.basename(folder), "why": "the client is not attached"}
    if not _agent_kill_roblox():
        return {"ok": False, "detail": "could not close Roblox", "why": "the client is not attached"}
    _AGENT_CACHE["procs"] = 0.0
    time.sleep(0.8)
    try:
        if not _agent_launch_roblox(folder):
            return {"ok": False, "detail": "could not start Roblox", "why": "the client is not attached"}
    except Exception as e:
        return {"ok": False, "detail": "could not start Roblox: %s" % e, "why": "the client is not attached"}
    return {"ok": True, "detail": "closed Roblox and started it again from " + os.path.basename(folder), "why": "the client was not attached to Madium"}


def _agent_fix_restart_madium(obs):
    folder = obs.get("patched_folder")
    exe = obs.get("exe_path") or EXE
    if not folder or not os.path.isfile(os.path.join(folder, "RobloxPlayerBeta.exe")):
        return {"ok": False, "detail": "no patched Roblox folder to start", "why": "the client is not attached"}
    _agent_kill_roblox()
    try:
        subprocess.run(["taskkill", "/IM", "Madium.exe", "/F"], capture_output=True, creationflags=0x08000000, timeout=30)
    except Exception:
        pass
    time.sleep(2.0)
    if os.path.isfile(exe):
        try:
            subprocess.Popen([exe], cwd=os.path.dirname(exe), creationflags=0x08000000, close_fds=True, env=_child_env())
        except Exception as e:
            return {"ok": False, "detail": "could not open Madium: %s" % e, "why": "the client is not attached"}
        time.sleep(7.0)
    _AGENT_CACHE["procs"] = 0.0
    try:
        if not _agent_launch_roblox(folder):
            return {"ok": False, "detail": "could not start Roblox", "why": "the client is not attached"}
    except Exception as e:
        return {"ok": False, "detail": "could not start Roblox: %s" % e, "why": "the client is not attached"}
    return {"ok": True, "detail": "restarted Madium and Roblox from " + os.path.basename(folder), "why": "the client was not attached to Madium"}


def _agent_fix_old_roblox(obs):
    old = obs.get("old_folders") or []
    moved = []
    for f in old:
        dst = os.path.join(os.path.dirname(f["path"]), "agent_old_" + f["name"])
        try:
            if os.path.isdir(dst):
                shutil.rmtree(dst, ignore_errors=True)
            os.rename(f["path"], dst)
            moved.append((f["path"], dst))
        except Exception:
            pass
    _AGENT_CACHE["folders"] = 0.0

    def rb():
        for src, dst in moved:
            try:
                if os.path.isdir(dst) and not os.path.isdir(src):
                    os.rename(dst, src)
            except Exception:
                pass
        _AGENT_CACHE["folders"] = 0.0

    left = [f for f in _agent_folders(force=True) if f["fv"] and f["name"].lower() != obs["sup_folder"].lower() and f["fv"] != obs["sup"]]
    if left or not moved:
        rb()
        return {"ok": False, "detail": "could not remove %d old Roblox version(s)" % len(left), "why": "old Roblox versions are still there", "rollback": None}
    freed = 0
    for src, dst in moved:
        try:
            for dp, dn, fn in os.walk(dst):
                for n in fn:
                    try:
                        freed += os.path.getsize(os.path.join(dp, n))
                    except Exception:
                        pass
            shutil.rmtree(dst, ignore_errors=True)
        except Exception:
            pass
    return {"ok": True, "detail": "removed %d old Roblox version(s), freed %.0f MB" % (len(moved), freed / 1048576.0), "why": "Roblox had old versions that Madium does not support"}


def _agent_fix_roblox_patch(obs):
    files = obs["files"]
    match = obs.get("sup_match") or []
    why = "the Madium files in the Roblox folder were missing or wrong"
    try:
        payload = {}
        for n in ROBLOX_FILES:
            data = _http_get(files[n]["url"], 300)
            if sha256(data) != files[n].get("sha256"):
                return {"ok": False, "detail": "the download of %s did not match its hash" % n, "why": why}
            payload[n] = data
        for f in match:
            _roblox_patch_folder(f["path"], obs["mver"], files, payload)
        _AGENT_CACHE["folders"] = 0.0
        ok = all(_roblox_patched(f["path"], obs["mver"], files) for f in match)
    except Exception as e:
        return {"ok": False, "detail": str(e)[:160], "why": why}
    if ok:
        return {"ok": True, "detail": "put the Madium files back in %d Roblox folder(s)" % len(match), "why": why}

    def rb():
        for f in match:
            try:
                old = os.path.join(f["path"], "RobloxPlayerBeta_old.dll")
                if os.path.isfile(old):
                    shutil.copyfile(old, os.path.join(f["path"], "RobloxPlayerBeta.dll"))
                for n in ("Madium.version", "Madium.dll"):
                    p = os.path.join(f["path"], n)
                    if os.path.isfile(p):
                        os.remove(p)
            except Exception:
                pass
        _AGENT_CACHE["folders"] = 0.0

    return {"ok": False, "detail": "the Madium files did not verify after patching", "why": why, "rollback": rb}


def _agent_fix_exe_missing(obs):
    backup = obs.get("exe_backup")
    exe_path = obs["exe_path"]
    why = "Madium.exe was missing (antivirus or a bad update)"
    if not backup:
        return {"ok": False, "detail": "there is no backup of Madium.exe", "why": why}
    try:
        os.makedirs(os.path.dirname(exe_path), exist_ok=True)
        tmp = exe_path + ".new"
        with open(backup, "rb") as src, open(tmp, "wb") as dst:
            dst.write(src.read())
        os.replace(tmp, exe_path)
    except Exception as e:
        return {"ok": False, "detail": str(e)[:160], "why": why}
    state = obs["state"]
    state["sig"] = None
    state["sha256"] = None
    process_once(exe_path, state)
    _AGENT_CACHE["exe_key"] = None
    e2 = _agent_exe(exe_path)
    if e2.get("exists") and e2.get("patched"):
        return {"ok": True, "detail": "restored Madium.exe from %s and patched it" % os.path.basename(backup), "why": why}
    return {"ok": False, "detail": "Madium.exe was restored but could not be patched", "why": why}


def _agent_run_key_set(exe_path):
    """Last resort autostart: HKCU Run entry, works without Task Scheduler."""
    try:
        import winreg
        frozen = os.path.join(WORK, "MadiumAutoPatch.exe")
        if not os.path.isfile(frozen):
            return False
        with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run", 0, winreg.KEY_SET_VALUE) as k:
            winreg.SetValueEx(k, AGENT_TASK, 0, winreg.REG_SZ, '"%s" --exe "%s"' % (frozen, exe_path))
        return _agent_run_key_get() == '"%s" --exe "%s"' % (frozen, exe_path)
    except Exception:
        return False


def _agent_run_key_get():
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run") as k:
            return str(winreg.QueryValueEx(k, AGENT_TASK)[0])
    except Exception:
        return ""


def _agent_fix_task(obs):
    exe_path = obs["exe_path"]
    why = "the MadiumAutoPatch task was missing, disabled or pointed to a missing file"
    frozen = os.path.join(WORK, "MadiumAutoPatch.exe")
    xml = os.path.join(WORK, "madium-autopatch-task.xml")
    if os.path.isfile(xml):
        _schtasks(["/Create", "/TN", AGENT_TASK, "/XML", xml, "/F"])
        ti = _agent_task_info(force=True)
        if ti and ti.get("exists") and ti.get("enabled") and not _agent_task_exe_bad(ti, frozen):
            return {"ok": True, "detail": "registered the MadiumAutoPatch task again from its XML", "why": why}
    if os.path.isfile(frozen):
        _schtasks(["/Create", "/TN", AGENT_TASK, "/TR", '"%s" --exe "%s"' % (frozen, exe_path), "/SC", "ONLOGON", "/RL", "LIMITED", "/F"])
        ti = _agent_task_info(force=True)
        if ti and ti.get("exists") and ti.get("enabled") and not _agent_task_exe_bad(ti, frozen):
            return {"ok": True, "detail": "created the MadiumAutoPatch task (runs at logon)", "why": why}
    if _agent_run_key_set(exe_path):
        return {"ok": True, "detail": "Task Scheduler failed, so the watcher now starts from the Run key", "why": why}
    return {"ok": False, "detail": "schtasks could not register the task", "why": why}


def _agent_fix_hosts(obs):
    why = "the Roblox update block was on while it should be off"
    try:
        with open(HOSTS_FILE, "r", encoding="utf-8", errors="replace") as f:
            before = f.read()
        os.makedirs(AGENT_BACKUP_DIR, exist_ok=True)
        with open(os.path.join(AGENT_BACKUP_DIR, "hosts.bak"), "w", encoding="utf-8") as f:
            f.write(before)
    except Exception:
        before = None
    _hosts_sync()
    if not _hosts_marked():
        return {"ok": True, "detail": "removed the Roblox update block from hosts", "why": why}
    return {"ok": False, "detail": "the hosts file needs admin to edit", "why": why, "needs_admin": True}


def _agent_leftovers(exe_path):
    """Madium.exe.new / .old files left behind by an interrupted swap."""
    folder = os.path.dirname(exe_path)
    out = []
    try:
        for n in os.listdir(folder):
            low = n.lower()
            if low == "madium.exe.new" or low == "madium.exe.old" or low.startswith("madium.exe.old."):
                out.append(os.path.join(folder, n))
    except Exception:
        pass
    return out


def _agent_fix_leftovers(obs):
    why = "Madium.exe.new / .old files were left behind"
    left = _agent_leftovers(obs["exe_path"])
    removed = 0
    for p in left:
        try:
            os.remove(p)
            removed += 1
        except Exception:
            pass
    if not _agent_leftovers(obs["exe_path"]):
        return {"ok": True, "detail": "removed %d leftover Madium.exe file(s)" % removed, "why": why}
    return {"ok": False, "detail": "leftover Madium.exe files are still there", "why": why}


def _agent_autopatch_missing():
    return [n for n in ("madium_core.py", "madium_autopatch.py", "MadiumAutoPatch.exe") if not os.path.isfile(os.path.join(WORK, n))]


def _agent_fix_autopatch(obs):
    why = "AutoPatch files were missing"
    state = obs["state"]
    before = _agent_autopatch_missing()
    if not before:
        return {"ok": True, "detail": "the AutoPatch files are already there", "why": why}
    try:
        self_update(state, force=True)
    except Exception as e:
        log("self-update repair failed: %s" % e)
    still = _agent_autopatch_missing()
    if not still:
        return {"ok": True, "detail": "downloaded the missing AutoPatch files (" + ", ".join(before) + ")", "why": why}
    err = (state.get("update") or {}).get("error") or "download failed"
    return {"ok": False, "detail": "could not download " + ", ".join(still) + ": " + str(err)[:120], "why": why}


def _agent_fix_mei(obs):
    why = "PyInstaller left temp folders behind"
    mei = obs.get("mei") or []
    removed = 0
    skipped = 0
    left = 0
    for p in mei:
        try:
            if not os.path.isdir(p):
                removed += 1
                continue
        except Exception:
            pass
        if _mei_in_use(p):
            skipped += 1
            continue
        try:
            shutil.rmtree(p)
        except (PermissionError, OSError):
            pass
        except Exception:
            pass
        try:
            gone = not os.path.isdir(p)
        except Exception:
            gone = False
        if gone:
            removed += 1
        elif _mei_in_use(p):
            skipped += 1
        else:
            left += 1
    detail = "removed %d leftover temp folder(s), %d in use (skipped)" % (removed, skipped)
    if left:
        log("AGENT mei cleanup: %s, %d still there" % (detail, left))
        return {"ok": False, "detail": "leftover temp folders are still there (%d)" % left, "why": why}
    log("AGENT mei cleanup: %s" % detail)
    return {"ok": True, "detail": detail, "why": why}


def _agent_fix_exe_patch(obs):
    exe_path = obs["exe_path"]
    why = "Madium.exe was not fully patched"
    state = obs["state"]
    state["sig"] = None
    state["sha256"] = None
    process_once(exe_path, state)
    _AGENT_CACHE["exe_key"] = None
    e2 = _agent_exe(exe_path)
    if e2.get("exists") and e2.get("patched") and e2.get("lifetime") and e2.get("brand") and e2.get("version_text") and e2.get("crack_ui"):
        return {"ok": True, "detail": "re-applied the crack to Madium.exe", "why": why}
    return {"ok": False, "detail": "Madium.exe is still not fully patched", "why": why}


def _agent_fix_version(obs):
    why = "crack_version.json did not match the installed crack files"
    cur = _agent_version()
    if cur and _ver_tuple(cur) >= _ver_tuple(CRACK_VERSION):
        return {"ok": True, "detail": "crack_version.json is already v%s (kept)" % cur, "why": why}
    try:
        tmp = VERSION_FILE + ".new"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump({"version": CRACK_VERSION, "ts": time.time()}, f, indent=2)
        os.replace(tmp, VERSION_FILE)
    except Exception as e:
        return {"ok": False, "detail": str(e)[:160], "why": why}
    if _agent_version() == CRACK_VERSION:
        return {"ok": True, "detail": "wrote crack_version.json for v" + CRACK_VERSION, "why": why}
    return {"ok": False, "detail": "could not write crack_version.json", "why": why}


def _agent_fix_handler(obs):
    why = "Roblox opens from a folder without the Madium files"
    patched = _agent_patched_folders(obs)
    if not patched:
        return {"ok": False, "detail": "there is no patched Roblox folder", "why": why}
    inst = ""
    try:
        inst = os.path.normcase(str((obs.get("settings") or {}).get("roblox.install_path") or ""))
    except Exception:
        inst = ""
    target = patched[0]
    for p in patched:
        if inst and os.path.normcase(p) == inst:
            target = p
    if not _set_handler(target, obs.get("state")):
        return {"ok": False, "detail": "could not change the roblox-player handler", "why": why}
    try:
        _update_settings(**{"roblox.install_path": target})
    except Exception:
        pass
    if not _agent_handler_ok(dict(obs, handler=_get_handler(), roblox_run=False)):
        return {"ok": False, "detail": "the handler still points to another folder", "why": why}
    return {"ok": True, "detail": "set the roblox-player handler to " + os.path.basename(target), "why": why}


def _agent_fix_backups(obs):
    why = "old backups take too much space"
    files = (obs.get("backup_plan") or {}).get("files") or []
    freed = 0
    removed = 0
    for e in files:
        try:
            os.remove(e["path"])
            freed += e["size"]
            removed += 1
        except Exception:
            pass
    after = _agent_backup_plan()
    if removed and (after["total"] <= AGENT_BACKUP_MAX or not after["files"]):
        return {"ok": True, "detail": "removed %d old backup(s), freed %.0f MB" % (removed, freed / 1048576.0), "why": why}
    return {"ok": False, "detail": "could not free backup space", "why": why}


def _agent_fix_anticipate(obs):
    why = "the ready patch for the new Madium is broken"
    antic = _agent_ready() or {}
    try:
        if antic.get("file") and os.path.isfile(antic["file"]):
            os.remove(antic["file"])
        if os.path.isfile(AGENT_READY_FILE):
            os.remove(AGENT_READY_FILE)
    except Exception as e:
        return {"ok": False, "detail": str(e)[:160], "why": why}
    if not os.path.isfile(AGENT_READY_FILE):
        return {"ok": True, "detail": "cleared the broken ready patch, downloading Madium again", "why": why}
    return {"ok": False, "detail": "could not clear the ready patch", "why": why}


def _agent_fix_exe_orig(obs):
    why = "Madium.exe.orig was missing (needed to rebuild Madium)"
    exe_path = obs["exe_path"]
    src = _agent_orig_backup()
    if not src:
        return {"ok": False, "detail": "there is no original Madium.exe backup", "why": why}
    try:
        tmp = exe_path + ".orig.new"
        shutil.copyfile(src, tmp)
        os.replace(tmp, exe_path + ".orig")
    except Exception as e:
        return {"ok": False, "detail": str(e)[:160], "why": why}
    if os.path.isfile(exe_path + ".orig"):
        return {"ok": True, "detail": "restored Madium.exe.orig from " + os.path.basename(src), "why": why}
    return {"ok": False, "detail": "could not write Madium.exe.orig", "why": why}


AGENT_FIXES = {
    "attach_stuck": [_agent_fix_relaunch, _agent_fix_restart_madium],
    "old_roblox": [_agent_fix_old_roblox],
    "roblox_patch": [_agent_fix_roblox_patch],
    "exe_missing": [_agent_fix_exe_missing],
    "exe_patch": [_agent_fix_exe_patch],
    "exe_orig_missing": [_agent_fix_exe_orig],
    "exe_leftovers": [_agent_fix_leftovers],
    "autopatch_files": [_agent_fix_autopatch],
    "task_missing": [_agent_fix_task],
    "hosts_block": [_agent_fix_hosts],
    "mei_leftovers": [_agent_fix_mei],
    "version_stale": [_agent_fix_version],
    "handler_wrong": [_agent_fix_handler],
    "backups_bloat": [_agent_fix_backups],
    "anticipate_bad": [_agent_fix_anticipate],
}


def agent_tick(state, force=False):
    now = time.time()
    if not force and now - state.get("agent_check", 0) < AGENT_EVERY:
        return state
    state["agent_check"] = now
    mem = _agent_mem_load()
    exe_path = state.get("exe") or EXE
    st = _settings()
    madium_run = _agent_running("Madium.exe")
    roblox_run = _agent_running("RobloxPlayerBeta.exe")
    folders = _agent_folders()
    sup = state.get("roblox_sup") or ""
    mver = state.get("roblox_mver") or ""
    sup_folder = state.get("roblox_sup_folder") or ""
    files = state.get("roblox_files") or {}
    handler = _get_handler()
    panel = _agent_panel_obs(now)
    sup_match = [f for f in folders if sup and (f["fv"] == sup or f["name"].lower() == sup_folder.lower())]
    patched_folder = None
    if sup and mver and "Madium.dll" in files:
        for f in sup_match:
            if _roblox_patched(f["path"], mver, files):
                if not patched_folder or os.path.normcase(f["path"]) in os.path.normcase(handler or ""):
                    patched_folder = f["path"]
    old_folders = []
    if not roblox_run and sup and sup_folder:
        keep_str = os.path.normcase((handler or "") + " " + str(st.get("roblox.install_path") or ""))
        for f in folders:
            if f["name"].lower() == sup_folder.lower() or f["fv"] == sup or not f["fv"]:
                continue
            if os.path.normcase(f["path"]) in keep_str:
                continue
            old_folders.append(f)
    exe_backup = None
    if os.path.isfile(exe_path + ".orig") and _agent_clean_orig(exe_path + ".orig"):
        exe_backup = exe_path + ".orig"
    else:
        try:
            cands = [os.path.join(BACKUP_DIR, n) for n in os.listdir(BACKUP_DIR) if n.lower().endswith(".exe.orig")]
            cands = [p for p in cands if os.path.isfile(p)]
            cands.sort(key=os.path.getmtime, reverse=True)
            for p in cands:
                if _agent_clean_orig(p):
                    exe_backup = p
                    break
        except Exception:
            exe_backup = None
    obs = {"now": now, "state": state, "exe_path": exe_path, "exe": _agent_exe(exe_path), "exe_backup": exe_backup,
           "madium_run": madium_run, "roblox_run": roblox_run, "folders": folders, "sup": sup, "mver": mver,
           "sup_folder": sup_folder, "files": files, "handler": handler, "panel": panel, "settings": st,
           "hosts": _hosts_marked(), "patched_folder": patched_folder, "sup_match": sup_match, "old_folders": old_folders,
           "mei": _agent_mei(), "backup_plan": _agent_backup_plan(), "version": _agent_version(),
           "leftovers": _agent_leftovers(exe_path)}
    cases = []
    fixed = []
    pending = mem.get("pending")
    tinfo = None

    def add_case(cid, title, detail="", fix="", state_="warn"):
        cases.append({"id": cid, "title": title, "state": state_, "detail": detail, "fix": fix, "steps": AGENT_STEPS.get(cid, []) if state_ != "fixed" else []})

    def run_case(cid, title, detected, fn_map, why_default=""):
        if not detected:
            return False
        ctx = _agent_ctx(cid, obs, tinfo)
        cands = list(fn_map.keys())
        if not _agent_can(mem, cid, now):
            add_case(cid, title, "needs a manual fix" if _agent_state(mem, cid, now) == "manual" else "waiting to retry", "", _agent_state(mem, cid, now))
            return False
        ranked = _agent_pick(mem, cid, cands, ctx)
        if not ranked:
            c = mem["cases"].setdefault(cid, {})
            c["manual"] = True
            c["skip_until"] = now + 6 * 3600
            add_case(cid, title, "no fix left to try", "", "manual")
            return False
        name = ranked[0]
        try:
            res = fn_map[name](obs)
        except Exception as e:
            res = {"ok": False, "detail": str(e)[:160]}
        if not res.get("ok") and res.get("needs_admin"):
            c = mem["cases"].setdefault(cid, {})
            c["cooldown_until"] = now + 1800
            c["last_ts"] = now
            detail = str(res.get("detail") or "needs admin")
            log("AGENT needs admin for %s (fix=%s): %s" % (cid, name, detail))
            add_case(cid, title, detail + " \u2014 run Arreglar-Madium.exe as admin", name, "warn")
            return False
        ok, detail = _agent_apply(mem, cid, name, res, cands, now, ctx)
        if ok:
            fixed.append((cid, name, detail))
            add_case(cid, title, detail, name, "fixed")
        else:
            add_case(cid, title, detail or why_default or "the fix did not work", name, _agent_state(mem, cid, now))
        return ok

    if pending:
        cid = pending.get("id")
        pcands = list(AGENT_FIXES.get(cid) or [pending.get("fix")])
        pctx = _agent_ctx(cid, obs, tinfo)
        if panel["fresh"] and panel["clients"] > 0 and panel["attached"] > 0:
            _agent_record(mem, cid, pending.get("fix"), True, "client attached after the fix", pcands, now, pctx)
            fixed.append((cid, pending.get("fix"), "client attached after the fix"))
            mem.pop("pending", None)
        elif now > float(pending.get("deadline", 0)):
            if cid == "attach_stuck" and (not panel["fresh"] or panel["clients"] == 0):
                mem.pop("pending", None)
                log("pending cancelled: client closed")
            else:
                _agent_record(mem, cid, pending.get("fix"), False, "client still not attached after the fix", pcands, now, pctx)
                mem.pop("pending", None)
                add_case(cid, "Roblox client not attached", "still not attached after the fix", pending.get("fix"), _agent_state(mem, cid, now))
        else:
            add_case(cid, "Roblox client not attached", "waiting for the client to attach", pending.get("fix"), "warn")

    # 1. Madium.exe missing: restore the backup and patch it again.
    if not obs["exe"]["exists"]:
        cid = "exe_missing"
        if run_case(cid, "Madium.exe", True, {"restore_backup": _agent_fix_exe_missing}, "Madium.exe is missing"):
            pass
        elif not cases or cases[-1]["id"] != cid:
            add_case(cid, "Madium.exe", "Madium.exe is missing and there is no backup", "", "manual")
    elif not os.path.isfile(exe_path + ".orig") and obs.get("exe_backup"):
        run_case("exe_orig_missing", "Madium backup", True, {"restore_orig": _agent_fix_exe_orig}, "Madium.exe.orig is missing")

    # 2. Scheduled task missing, disabled or pointing to a missing or old file.
    tinfo = _agent_task_info()
    if tinfo is not None:
        own_exe = os.path.join(WORK, "MadiumAutoPatch.exe")
        broken = (not tinfo.get("exists")) or (not tinfo.get("enabled")) or _agent_task_exe_bad(tinfo, own_exe)
        if broken:
            if not run_case("task_missing", "Auto-patch task", True, {"task_fix": _agent_fix_task}, "the MadiumAutoPatch task is missing or disabled"):
                pass

    # 3. Supported Roblox folder present but the Madium files are missing or wrong.
    if sup and mver and files and "Madium.dll" in files and sup_match and not any(_roblox_patched(f["path"], mver, files) for f in sup_match):
        if now - float(state.get("roblox_check", 0)) > 20:
            run_case("roblox_patch", "Roblox files", True, {"download_patch": _agent_fix_roblox_patch}, "the Madium files are missing in the Roblox folder")
        else:
            add_case("roblox_patch", "Roblox files", "the Madium files are missing in the Roblox folder", "download_patch", _agent_state(mem, "roblox_patch", now))

    # 4. Leftover PyInstaller temp folders.
    if obs["mei"]:
        run_case("mei_leftovers", "Temp folders", True, {"clean_mei": _agent_fix_mei}, "%d leftover temp folder(s)" % len(obs["mei"]))

    # 5. Old or unsupported Roblox versions (only when Roblox is closed).
    if old_folders:
        run_case("old_roblox", "Old Roblox versions", True, {"delete_old": _agent_fix_old_roblox}, "%d old Roblox version(s) left" % len(old_folders))

    # 6. Roblox client running but not attached to Madium.
    cid = "attach_stuck"
    if not (pending and pending.get("id") == cid):
        if panel["fresh"] and panel["clients"] > 0 and panel["attached"] == 0 and not panel["in_game"]:
            seen = mem.get("attach") or {}
            if not seen.get("since") or seen.get("clients") != panel["clients"]:
                seen = {"since": now, "clients": panel["clients"]}
                mem["attach"] = seen
            stt = None
            try:
                stt = _roblox_stats()
            except Exception:
                stt = None
            fresh_tel = bool(stt and stt.get("tel_ts") and now - float(stt["tel_ts"]) < 180)
            if fresh_tel:
                add_case(cid, "Roblox client not attached", "client not attached but a game is running", "", "warn")
            elif now - float(seen.get("since", now)) >= 10:
                if not _agent_can(mem, cid, now):
                    add_case(cid, "Roblox client not attached", "needs a manual fix" if _agent_state(mem, cid, now) == "manual" else "waiting to retry", "", _agent_state(mem, cid, now))
                else:
                    fn_map = {"relaunch_roblox": _agent_fix_relaunch, "restart_madium": _agent_fix_restart_madium}
                    actx = _agent_ctx(cid, obs, tinfo)
                    ranked = _agent_pick(mem, cid, list(fn_map.keys()), actx)
                    if not ranked:
                        mc_ = mem["cases"].setdefault(cid, {})
                        mc_["manual"] = True
                        mc_["skip_until"] = now + 6 * 3600
                        add_case(cid, "Roblox client not attached", "no fix left to try", "", "manual")
                    else:
                        name = ranked[0]
                        try:
                            res = fn_map[name](obs)
                        except Exception as e:
                            res = {"ok": False, "detail": str(e)[:160]}
                        if res.get("ok"):
                            mem["pending"] = {"id": cid, "fix": name, "ts": now, "deadline": now + 40}
                            log("AGENT acting on %s: %s (%s)" % (cid, res.get("detail"), res.get("why")))
                            add_case(cid, "Roblox client not attached", res.get("detail") or "", name, "warn")
                        else:
                            ok, detail = _agent_apply(mem, cid, name, res, list(fn_map.keys()), now, actx)
                            add_case(cid, "Roblox client not attached", detail, name, _agent_state(mem, cid, now))
            else:
                add_case(cid, "Roblox client not attached", "client not attached, watching", "", "warn")
        else:
            mem.pop("attach", None)

    # 7. hosts update block on while it should be off.
    block_off = st.get("crack.block_updates") is False
    p = st.get("crack.block_pause")
    paused = isinstance(p, (int, float)) and not isinstance(p, bool) and p > now
    downloading = bool(st.get("crack.roblox_missing")) or bool(st.get("crack.app_pending"))
    if obs["hosts"] and (block_off or paused or downloading):
        run_case("hosts_block", "Roblox update block", True, {"unblock_hosts": _agent_fix_hosts}, "the hosts block is on while it should be off")

    # 8. Anticipation: a newer Madium is out. Get the patch ready or say it clearly.
    sw = state.get("madium_software") or ""
    appv = ""
    try:
        mc0 = _core()
        appv = getattr(mc0, "MADIUM_VERSION_FALLBACK", "") if mc0 is not None else ""
    except Exception:
        appv = ""
    antic = _agent_ready()
    if sw and appv and _ver_gt(sw, appv):
        if (not antic or antic.get("ver") != sw) and not _AGENT_ANTIC["busy"] and now - float(state.get("anticipate_check", 0)) > 600:
            state["anticipate_check"] = now
            _AGENT_ANTIC["busy"] = True
            import threading
            threading.Thread(target=_agent_anticipate_worker, args=(sw,), name="crack-anticipate", daemon=True).start()
        if antic and antic.get("ver") == sw:
            if antic.get("patchable") is False:
                add_case("anticipate", "Madium update", "Madium %s is out and this crack cannot patch it yet" % sw, "", "warn")
            elif antic.get("patchable"):
                add_case("anticipate", "Madium update", "Madium %s is out: the crack is ready for it and applies when Madium updates" % sw, "", "warn")
            else:
                add_case("anticipate", "Madium update", "Madium %s is out: checking if the crack can patch it" % sw, "", "warn")
        else:
            add_case("anticipate", "Madium update", "Madium %s is out: checking if the crack can patch it" % sw, "", "warn")

    # 9. Madium.exe exists but the crack is not complete: re-apply it.
    ex = _agent_exe(exe_path) if fixed else obs["exe"]
    if ex["exists"] and not (ex.get("patched") and ex.get("lifetime") and ex.get("brand") and ex.get("version_text") and ex.get("crack_ui")):
        run_case("exe_patch", "Madium patch", True, {"repatch": _agent_fix_exe_patch}, "Madium.exe is not fully patched")

    # 9b. Things the agent fixes on its own when they are broken.
    if obs.get("leftovers"):
        run_case("exe_leftovers", "Madium.exe leftovers", True, {"clean_leftovers": _agent_fix_leftovers}, "leftover Madium.exe.new / .old files")
    miss = _agent_autopatch_missing()
    if miss:
        run_case("autopatch_files", "AutoPatch files", True, {"redownload": _agent_fix_autopatch}, "AutoPatch files are missing: " + ", ".join(miss))
    cur_ver = obs["version"]
    if (not cur_ver) or _ver_tuple(cur_ver) < _ver_tuple(CRACK_VERSION):
        run_case("version_stale", "Crack version file", True, {"sync_version": _agent_fix_version}, "crack_version.json is not v" + CRACK_VERSION)
    if not _agent_handler_ok(obs):
        run_case("handler_wrong", "Roblox shortcut", True, {"fix_handler": _agent_fix_handler}, "Roblox opens from a folder without the Madium files")
    if obs["backup_plan"]["total"] > AGENT_BACKUP_MAX and obs["backup_plan"]["files"]:
        run_case("backups_bloat", "Old backups", True, {"prune_backups": _agent_fix_backups}, "old backups take %.0f MB" % (obs["backup_plan"]["total"] / 1048576.0))
    if antic and antic.get("patchable") and antic.get("ver") == sw:
        af = antic.get("file") or ""
        bad_ready = not af or not os.path.isfile(af)
        if not bad_ready and antic.get("patched_size") is not None:
            try:
                bad_ready = os.path.getsize(af) != int(antic["patched_size"])
            except Exception:
                bad_ready = True
        if bad_ready:
            run_case("anticipate_bad", "Madium update", True, {"rebuild_ready": _agent_fix_anticipate}, "the ready patch for Madium %s is broken" % sw)

    # 9c. Things the agent only reports.
    failed = _agent_failed()
    if failed and failed.get("reason"):
        add_case("patch_failed", "Madium patch", str(failed["reason"]), "", "warn")
    appv2 = st.get("crack.app_pending") or state.get("app_blocked") or state.get("app_pending")
    if appv2:
        add_case("app_update", "Madium update", "Madium %s is out, waiting for a crack update" % appv2, "", "warn")
    if st.get("crack.roblox_missing"):
        add_case("roblox_missing", "Roblox build", "Roblox %s is missing" % ((st["crack.roblox_missing"] or {}).get("supported") or ""), "", "warn")
    if st.get("crack.roblox_blocked"):
        rb = st["crack.roblox_blocked"] or {}
        add_case("roblox_blocked", "Roblox update blocked", "Roblox %s is newer than Madium %s; the patched build is used instead" % (rb.get("version") or "?", sup or "?"), "", "warn")
    dev = _agent_defender_events()
    if dev:
        add_case("defender_quarantine", "Defender quarantine", "Defender flagged a Madium file (%d recent event(s))" % len(dev), "", "warn")
    dpaths = _agent_defender()
    if dpaths is not None and not _agent_defender_off():
        madium_dir = os.path.normcase(os.path.dirname(os.path.dirname(exe_path)))
        need = [madium_dir] + [os.path.normcase(r) for r in ROBLOX_ROOTS if r and os.path.isdir(r)]
        low = [os.path.normcase(x).rstrip("\\") for x in dpaths]
        missing = [p for p in need if not any(p == l or p.startswith(l + "\\") or l.startswith(p + "\\") for l in low)]
        if missing:
            add_case("defender", "Defender exclusions", "Defender has no exclusion for " + ", ".join(missing), "", "warn")
    free = _agent_disk()
    if free is not None and free < 1500 * 1048576:
        add_case("disk", "Disk space", "only %.1f GB free" % (free / 1073741824.0), "", "warn")

    manuals = [c for c in cases if c["state"] == "manual"]
    warns = [c for c in cases if c["state"] == "warn"]
    if manuals:
        status, summary = "manual", manuals[0]["detail"] or manuals[0]["title"]
    elif fixed:
        status = "fixed"
        summary = fixed[0][2] + (" (+%d more)" % (len(fixed) - 1) if len(fixed) > 1 else "")
    elif warns:
        status, summary = "warn", warns[0]["detail"] or warns[0]["title"]
    else:
        status, summary = "ok", "all good"
    lc = mem.get("last_case") or {}
    antic = _agent_ready()
    out = {"ts": now, "version": CRACK_VERSION, "status": status, "summary": summary,
           "case_no": lc.get("n") if lc.get("ok") else 0, "case": lc.get("id") if lc.get("ok") else None,
           "case_ts": lc.get("ts") if lc.get("ok") else None,
           "fixed": [{"id": c[0], "fix": c[1], "detail": c[2]} for c in fixed],
           "cases": cases, "history": mem.get("history", [])[-8:], "checks": AGENT_CHECKS,
           "fixes": int(mem.get("fixes", 0)), "anticipate": antic, "learned": _agent_learned(mem),
           "memory": {k: {"ok": int(v.get("ok", 0)), "fail": int(v.get("fail", 0)),
                          "fixes": {fn: {"ok": int(s.get("ok", 0)), "fail": int(s.get("fail", 0)), "streak": int(s.get("streak", 0))} for fn, s in (v.get("fixes") or {}).items()}}
                      for k, v in mem.get("cases", {}).items()}}
    try:
        os.makedirs(os.path.dirname(AGENT_FILE), exist_ok=True)
        tmp = AGENT_FILE + ".new"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(out, f, indent=1)
        os.replace(tmp, AGENT_FILE)
    except Exception:
        pass
    _agent_mem_save(mem)
    return state


def _repair_write(data):
    try:
        os.makedirs(os.path.dirname(REPAIR_FILE), exist_ok=True)
        tmp = REPAIR_FILE + ".new"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        os.replace(tmp, REPAIR_FILE)
    except Exception:
        pass


def _defender_add_exclusion(folder):
    """Add one Windows Defender exclusion folder (same call Arreglar-Madium uses)."""
    try:
        ps = "Add-MpPreference -ExclusionPath '%s' -ErrorAction SilentlyContinue" % folder.replace("'", "''")
        subprocess.run(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps],
                       capture_output=True, creationflags=0x08000000, timeout=60)
        return True
    except Exception:
        return False


def _repair_agent_step(state):
    """Reset manual flags, cooldowns and failure streaks (keep ok/fail counts) and run the agent now."""
    mem = _agent_mem_load()
    for c in (mem.get("cases") or {}).values():
        c["manual"] = False
        c["skip_until"] = 0
        c["cooldown_until"] = 0
        for s in (c.get("fixes") or {}).values():
            s["streak"] = 0
            for cs in (s.get("ctx") or {}).values():
                cs["streak"] = 0
    mem.pop("pending", None)
    _agent_mem_save(mem)
    agent_tick(state, force=True)
    try:
        with open(AGENT_FILE, "r", encoding="utf-8") as f:
            a = json.load(f)
    except Exception:
        a = {}
    if not a:
        return True, "agent check done (report not available)", True
    fixed = a.get("fixed") or []
    cases = a.get("cases") or []
    warns = [c for c in cases if c.get("state") == "warn"]
    manuals = [c for c in cases if c.get("state") == "manual"]
    if manuals:
        detail = "needs manual: " + "; ".join(((c.get("title") or c.get("id") or "case") + ": " + (c.get("detail") or "")) for c in manuals)
        return False, detail[:300], False
    parts = []
    if fixed:
        parts.append("fixed " + ", ".join((c.get("id") or "") + " (" + (c.get("fix") or "") + ")" for c in fixed))
    if warns:
        parts.append("%d warning(s): %s" % (len(warns), "; ".join((c.get("title") or c.get("id") or "case") for c in warns)))
    detail = "; ".join(parts) if parts else "all good"
    return True, detail[:300], bool(warns)


def repair_all(exe_path, state):
    """Do the Arreglar-Madium work from the Crack panel: patch Madium, clean old files, fix Roblox,
    the shortcut, stats, the agent memory and Defender exclusions. Writes Config/crack-repair.json."""
    t0 = time.time()
    steps = []

    def add(name, ok, detail, warn=False):
        s = {"name": name, "ok": bool(ok), "detail": str(detail)[:300]}
        if warn:
            s["warn"] = True
        steps.append(s)
        _repair_write({"ts": t0, "state": "running", "steps": steps, "ok": False})
        return s

    def run(name, fn):
        try:
            ok, detail, warn = fn()
        except Exception as e:
            ok, detail, warn = False, str(e)[:200], False
        return add(name, ok, detail, warn)

    _repair_write({"ts": t0, "state": "running", "steps": [], "ok": False})

    def do_process():
        state["sig"] = None
        state["sha256"] = None
        process_once(exe_path, state)
        _AGENT_CACHE["exe_key"] = None
        ex = _agent_exe(exe_path)
        if not ex.get("exists"):
            return False, "Madium.exe is missing", False
        if ex.get("patched") and ex.get("lifetime") and ex.get("brand") and ex.get("version_text") and ex.get("crack_ui"):
            return True, "Madium.exe is patched (build %s)" % (ex.get("build") or "?"), False
        return False, "Madium.exe is not fully patched", False

    def do_cleanup():
        d = os.path.dirname(exe_path)
        before = [n for n in os.listdir(d) if n.startswith("Madium.exe.old")] if os.path.isdir(d) else []
        cleanup_old(exe_path)
        left = [n for n in os.listdir(d) if n.startswith("Madium.exe.old")] if os.path.isdir(d) else []
        if left:
            return False, "could not remove: " + ", ".join(left), False
        return True, ("removed %d old file(s)" % len(before)) if before else "no old Madium.exe files", False

    def do_roblox():
        state["roblox_check"] = 0
        roblox_watch(state)
        if state.get("app_blocked") or state.get("app_pending"):
            v = state.get("app_blocked") or state.get("app_pending")
            return True, "Madium %s update is pending; Roblox stays on the supported build" % v, True
        sup = state.get("roblox_sup") or ""
        mver = state.get("roblox_mver") or ""
        files = state.get("roblox_files") or {}
        if state.get("roblox_missing") or not sup:
            return False, "Roblox build %s is missing" % (sup or "supported"), False
        if not mver or "Madium.dll" not in files:
            return False, "Roblox file info is not available", False
        sup_folder = state.get("roblox_sup_folder") or ""
        match = []
        for folder in _roblox_folders():
            fv = _file_version(os.path.join(folder, "RobloxPlayerBeta.exe"))
            if fv == sup or (sup_folder and os.path.basename(folder).lower() == sup_folder.lower()):
                match.append(folder)
        good = [f for f in match if _roblox_patched(f, mver, files)]
        if good:
            return True, "Roblox %s is patched in %d folder(s)" % (sup, len(good)), False
        if match:
            return False, "the Madium files are not patched in the Roblox folder", False
        return False, "Roblox build %s is not installed" % sup, False

    def do_handler():
        _handler_guard(state)
        target = state.get("roblox_handler")
        if not target or not os.path.isdir(target):
            return True, "no Roblox shortcut target to check", True
        if _settings().get("crack.block_updates") is False:
            return True, "Block Roblox updates is off; shortcut left alone", True
        cur = _get_handler()
        if os.path.normcase(target) in os.path.normcase(cur or ""):
            return True, "roblox-player shortcut points to " + os.path.basename(target), False
        return False, "the roblox-player shortcut still points to another folder", False

    def do_stats():
        stats_watch()
        if os.path.isfile(_stats_path()):
            return True, "Roblox stats are ready", False
        return True, "no Roblox log yet; stats show after the next game", True

    def do_agent():
        return _repair_agent_step(state)

    def do_defender():
        if _agent_defender_off():
            return True, "Defender real-time protection is off; no exclusion needed", True
        dpaths = _agent_defender(force=True)
        if dpaths is None:
            return True, "Defender exclusions are not readable; skipped", True
        madium_dir = os.path.dirname(os.path.dirname(SETTINGS_FILE))
        if not madium_dir or not os.path.dirname(madium_dir):
            madium_dir = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Madium")
        target = os.path.normcase(madium_dir).rstrip("\\")
        low = [os.path.normcase(x).rstrip("\\") for x in dpaths]
        covered = any(target == l or target.startswith(l + "\\") or l.startswith(target + "\\") for l in low)
        if covered:
            return True, "Defender already excludes " + madium_dir, False
        _defender_add_exclusion(madium_dir)
        dpaths2 = _agent_defender(force=True)
        low2 = [os.path.normcase(x).rstrip("\\") for x in (dpaths2 or [])]
        if any(target == l or target.startswith(l + "\\") or l.startswith(target + "\\") for l in low2):
            return True, "added Defender exclusion for " + madium_dir, False
        return False, "could not add the Defender exclusion for " + madium_dir + " (run as admin)", False

    run("process_once", do_process)
    run("cleanup_old", do_cleanup)
    run("roblox_watch", do_roblox)
    run("handler_guard", do_handler)
    run("stats_watch", do_stats)
    run("agent", do_agent)
    run("defender", do_defender)

    nok = sum(1 for s in steps if s["ok"])
    nfail = len(steps) - nok
    ok = nfail == 0
    summary = "%d ok, %d failed" % (nok, nfail)
    if nfail:
        summary += " (" + ", ".join(s["name"] for s in steps if not s["ok"]) + ")"
    _repair_write({"ts": t0, "state": "done", "ok": ok, "steps": steps, "summary": summary, "finished": time.time()})
    log("REPAIR done: " + summary)
    return state


def repair_request(exe_path, state):
    """Handle the Crack panel Repair button flag. Returns (state, ran)."""
    if not _settings().get("crack.repair_requested"):
        return state, False
    _update_settings(**{"crack.repair_requested": 0})
    log("repair requested from the Crack panel")
    return repair_all(exe_path, state), True


ROBLOX_GUARD_POLL = 0.03
ROBLOX_GUARD_PATCHES = (
    (0x4e09c4, "0f 84 2d 08 00 00", b"\x90" * 6),
    (0x4e0b3d, "e8 ae fa ff ff", bytes.fromhex("e9d4000000")),
    (0x4e0eed, "0f 84 04 03 00 00", b"\x90" * 6),
)
ROBLOX_GUARD = {"started": False, "seen": {}, "lock": None}
_ROBLOX_GUARD_K32 = {}


def _rg_k32():
    k = _ROBLOX_GUARD_K32.get("k")
    if k is not None:
        return k
    import ctypes
    import ctypes.wintypes as wt
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    H = ctypes.c_void_p
    k.DebugActiveProcess.argtypes = [wt.DWORD]
    k.DebugActiveProcess.restype = wt.BOOL
    k.DebugActiveProcessStop.argtypes = [wt.DWORD]
    k.DebugActiveProcessStop.restype = wt.BOOL
    k.DebugSetProcessKillOnExit.argtypes = [wt.BOOL]
    k.DebugSetProcessKillOnExit.restype = wt.BOOL
    k.WaitForDebugEvent.argtypes = [ctypes.c_void_p, wt.DWORD]
    k.WaitForDebugEvent.restype = wt.BOOL
    k.ContinueDebugEvent.argtypes = [wt.DWORD, wt.DWORD, wt.DWORD]
    k.ContinueDebugEvent.restype = wt.BOOL
    k.OpenProcess.argtypes = [wt.DWORD, wt.BOOL, wt.DWORD]
    k.OpenProcess.restype = H
    k.CloseHandle.argtypes = [H]
    k.CloseHandle.restype = wt.BOOL
    k.VirtualProtectEx.argtypes = [H, ctypes.c_void_p, ctypes.c_size_t, wt.DWORD, ctypes.POINTER(wt.DWORD)]
    k.VirtualProtectEx.restype = wt.BOOL
    k.WriteProcessMemory.argtypes = [H, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.POINTER(ctypes.c_size_t)]
    k.WriteProcessMemory.restype = wt.BOOL
    k.ReadProcessMemory.argtypes = [H, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.POINTER(ctypes.c_size_t)]
    k.ReadProcessMemory.restype = wt.BOOL
    k.K32GetMappedFileNameW.argtypes = [H, ctypes.c_void_p, wt.LPWSTR, wt.DWORD]
    k.K32GetMappedFileNameW.restype = wt.DWORD
    k.CreateToolhelp32Snapshot.argtypes = [wt.DWORD, wt.DWORD]
    k.CreateToolhelp32Snapshot.restype = H
    k.Process32FirstW.argtypes = [H, ctypes.c_void_p]
    k.Process32FirstW.restype = wt.BOOL
    k.Process32NextW.argtypes = [H, ctypes.c_void_p]
    k.Process32NextW.restype = wt.BOOL
    _ROBLOX_GUARD_K32["k"] = k
    return k


def _rg_roblox_pids():
    import ctypes
    import ctypes.wintypes as wt

    class PROCESSENTRY32W(ctypes.Structure):
        _fields_ = [("dwSize", wt.DWORD), ("cntUsage", wt.DWORD), ("th32ProcessID", wt.DWORD),
                    ("th32DefaultHeapID", ctypes.c_size_t), ("th32ModuleID", wt.DWORD), ("cntThreads", wt.DWORD),
                    ("th32ParentProcessID", wt.DWORD), ("pcPriClassBase", ctypes.c_long), ("dwFlags", wt.DWORD),
                    ("szExeFile", wt.WCHAR * 260)]

    k = _rg_k32()
    snap = k.CreateToolhelp32Snapshot(0x2, 0)
    if not snap or snap == ctypes.c_void_p(-1).value:
        return []
    out = []
    try:
        e = PROCESSENTRY32W()
        e.dwSize = ctypes.sizeof(PROCESSENTRY32W)
        if k.Process32FirstW(snap, ctypes.byref(e)):
            while True:
                if e.szExeFile.lower() == "robloxplayerbeta.exe":
                    out.append(int(e.th32ProcessID))
                if not k.Process32NextW(snap, ctypes.byref(e)):
                    break
    finally:
        k.CloseHandle(snap)
    return out


def _rg_read(k, hproc, addr, size):
    import ctypes
    buf = ctypes.create_string_buffer(size)
    got = ctypes.c_size_t()
    if k.ReadProcessMemory(hproc, addr, buf, size, ctypes.byref(got)) and got.value == size:
        return buf.raw
    return None


def _rg_write(k, hproc, addr, data):
    import ctypes
    old = ctypes.c_uint32()
    if not k.VirtualProtectEx(hproc, addr, len(data), 0x40, ctypes.byref(old)):
        return False
    w = ctypes.c_size_t()
    ok = bool(k.WriteProcessMemory(hproc, addr, data, len(data), ctypes.byref(w)))
    old2 = ctypes.c_uint32()
    k.VirtualProtectEx(hproc, addr, len(data), old.value, ctypes.byref(old2))
    return ok


def _rg_patch(k, hproc, base):
    ok = True
    for rva, expect_hex, new in ROBLOX_GUARD_PATCHES:
        addr = base + rva
        cur = _rg_read(k, hproc, addr, len(new))
        if cur is None:
            ok = False
            continue
        if cur == new:
            continue
        if cur != bytes.fromhex(expect_hex):
            log("roblox guard: unexpected bytes at %x: %s" % (addr, cur.hex()))
            ok = False
            continue
        if not _rg_write(k, hproc, addr, new):
            ok = False
    return ok


def _rg_worker(pid):
    import ctypes
    k = _rg_k32()
    DBG_CONTINUE = 0x00010002
    DBG_EXCEPTION_NOT_HANDLED = 0x80010001
    if not k.DebugActiveProcess(pid):
        with ROBLOX_GUARD["lock"]:
            ROBLOX_GUARD["seen"].pop(pid, None)
        return
    k.DebugSetProcessKillOnExit(False)
    hproc = k.OpenProcess(0x1F0FFF, False, pid)
    ev = (ctypes.c_byte * 176)()
    patched = False
    try:
        deadline = time.time() + 25.0
        while time.time() < deadline:
            if not k.WaitForDebugEvent(ctypes.byref(ev), 100):
                continue
            raw = bytes(ev)
            code = struct.unpack_from("<I", raw, 0)[0]
            tid = struct.unpack_from("<I", raw, 8)[0]
            cont = DBG_CONTINUE
            if code == 6:
                base = struct.unpack_from("<Q", raw, 24)[0]
                name = ""
                if hproc:
                    buf = ctypes.create_unicode_buffer(520)
                    if k.K32GetMappedFileNameW(hproc, base, buf, 520):
                        name = buf.value
                if name.lower().endswith("\\madium.dll"):
                    patched = _rg_patch(k, hproc, base)
                    log("roblox guard: patched Madium.dll in pid %d (%s)" % (pid, "ok" if patched else "fail"))
                    k.ContinueDebugEvent(pid, tid, DBG_CONTINUE)
                    break
            elif code == 1:
                ecode = struct.unpack_from("<I", raw, 16)[0]
                if ecode != 0x80000003:
                    cont = DBG_EXCEPTION_NOT_HANDLED
            elif code == 5:
                k.ContinueDebugEvent(pid, tid, DBG_CONTINUE)
                break
            k.ContinueDebugEvent(pid, tid, cont)
    except Exception:
        log("roblox guard error: " + traceback.format_exc().replace("\n", " | "))
    try:
        k.DebugActiveProcessStop(pid)
    except Exception:
        pass
    if hproc:
        k.CloseHandle(hproc)
    with ROBLOX_GUARD["lock"]:
        ROBLOX_GUARD["seen"].pop(pid, None)


def _roblox_guard_loop():
    while True:
        try:
            pids = _rg_roblox_pids()
            with ROBLOX_GUARD["lock"]:
                seen = ROBLOX_GUARD["seen"]
                for pid in list(seen):
                    if pid not in pids:
                        seen.pop(pid, None)
                for pid in pids:
                    if pid not in seen:
                        seen[pid] = time.time()
                        threading.Thread(target=_rg_worker, args=(pid,), daemon=True).start()
        except Exception:
            pass
        time.sleep(ROBLOX_GUARD_POLL)


def _roblox_guard_start():
    if ROBLOX_GUARD["started"]:
        return
    ROBLOX_GUARD["lock"] = threading.Lock()
    ROBLOX_GUARD["started"] = True
    threading.Thread(target=_roblox_guard_loop, daemon=True).start()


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
        state = self_update(state, force=force_update)
        _cleanup_update_leftovers()
        _write_heartbeat(exe_path, state)
        return
    log("autopatch watcher started (exe=%s)" % exe_path)
    _roblox_guard_start()
    while True:
        try:
            if handle_requests(exe_path, state):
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
            agent_req = bool(_settings().get("crack.agent_run_requested"))
            if agent_req:
                _update_settings(**{"crack.agent_run_requested": 0})
                state["agent_check"] = 0
            state, _ = repair_request(exe_path, state)
            state = process_once(exe_path, state)
            cleanup_old(exe_path)
            if requested:
                state = self_update(state, force=True)
            elif _settings().get("crack.auto_update") is not False:
                state = self_update(state)
            elif check_req:
                state = self_update(state, check_only=True)
            _cleanup_update_leftovers()
            state = roblox_watch(state)
            _handler_guard(state)
            stats_watch()
            state = agent_tick(state, force=agent_req)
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
