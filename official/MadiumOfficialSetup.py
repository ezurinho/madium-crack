#!/usr/bin/env python3
"""Madium Setup (cracked): runs the official Madium installer UI and patches the result.

The official installer app (Flutter) is extracted from the original installer CAB and
started as is. A hidden watcher patches Bin/Madium.exe (license + Lifetime + made by
Ezur746) as soon as the installer writes it, copies the AutoPatch files and patches
Roblox with the small proxy DLL (no debugger, no task, no extra process).
"""
import datetime
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import zipfile

import madium_core as mc

NO_WINDOW = 0x08000000
DEFAULT_DIR = os.path.join(os.environ.get("LOCALAPPDATA", r"C:\Users\Administrator\AppData\Local"), "Madium")
ORIGINAL_SHAS = (
    "c2d79e2ad73267bb833e8b4ae93bfc45f397208a0d6c6099b1b3153af469f003",
    "580eb0504001e9f3a4b918c76793653c30077ef52376ffec637289e59e70e538",
    "38371c78216e75663becd53fbd2abaf7f61513dd0a163cee71cb4263ac1fa0c0",
    "8d847c7add7abefe166e49462f714de94dcb570b1d3a0a16976d477c6783e093",
)
ORIGINAL_SHA = ORIGINAL_SHAS[-1]
OFFICIAL_URL = "https://165.245.199.89/ui/Madium.exe"


def _ver_tuple(v):
    try:
        return tuple(int(x) for x in str(v).strip().split(".")[:4])
    except Exception:
        return (0,)


def installed_crack_version(base=None):
    ap_dir = os.path.join(base or DEFAULT_DIR, "AutoPatch")
    try:
        with open(os.path.join(ap_dir, "crack_version.json"), "r", encoding="utf-8") as f:
            return str(json.load(f).get("version") or "")
    except Exception:
        return ""


def newer_installed(base=None):
    iv = installed_crack_version(base)
    if iv and _ver_tuple(iv) > _ver_tuple(mc.CRACK_VERSION):
        return iv
    return ""


def resource_path(name):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, name)


def _child_env():
    """Env for child processes: drop PyInstaller's inherited _PYI_* vars so a frozen child
    (MadiumAutoPatch.exe) extracts its own temp folder instead of locking the parent's _MEI."""
    env = dict(os.environ)
    for k in list(env):
        if k.startswith("_PYI_") or k.startswith("_MEI"):
            env.pop(k, None)
    env["PYINSTALLER_RESET_ENVIRONMENT"] = "1"
    return env


def log(msg, log_path=None):
    try:
        line = time.strftime("%Y-%m-%d %H:%M:%S") + " " + msg + "\n"
        if log_path:
            with open(log_path, "a", encoding="utf-8") as f:
                f.write(line)
    except Exception:
        pass


def _autopatch_missing_files(base):
    ap_dir = os.path.join(base, "AutoPatch")
    miss = [n for n in ("madium_autopatch.py", "madium_core.py") if not os.path.isfile(os.path.join(ap_dir, n))]
    if not os.path.isfile(os.path.join(ap_dir, "MadiumAutoPatch.exe")):
        miss.append("MadiumAutoPatch.exe")
    return miss


def install_autopatch_files(target_dir, log_path=None):
    """Copy the AutoPatch files into the Madium folder. The patched Madium app starts the
    watcher by itself while it is open; no task or Run key is created."""
    ap_dir = os.path.join(target_dir, "AutoPatch")
    os.makedirs(ap_dir, exist_ok=True)
    _add_defender_exclusion(target_dir)
    newer = newer_installed(target_dir)
    if newer:
        log("autopatch: installed crack v%s is newer than this tool (v%s); keeping the installed files" % (newer, mc.CRACK_VERSION), log_path)
    for name in ("madium_autopatch.py", "madium_core.py", "MadiumAutoPatch.exe"):
        dst = os.path.join(ap_dir, name)
        if newer and os.path.isfile(dst):
            continue
        src = _find_file(name)
        if src and os.path.abspath(src) != os.path.abspath(dst):
            try:
                shutil.copyfile(src, dst)
            except Exception as e:
                log("autopatch copy %s failed: %s" % (name, e), log_path)
    log("autopatch: files copied to %s (started by Madium when it opens)" % ap_dir, log_path)
    return True


def install_dir_from_state():
    p = os.path.join(DEFAULT_DIR, "Installer", "install-state.json")
    try:
        j = json.load(open(p, encoding="utf-8"))
        loc = j.get("installLocation")
        if loc and os.path.isdir(loc):
            return loc
    except Exception:
        pass
    return DEFAULT_DIR


def _patch_download(dl, log_path):
    try:
        data = open(dl, "rb").read()
    except Exception:
        return False
    if mc.sha256(data) not in ORIGINAL_SHAS:
        return False
    out, notes = mc.build_full(data, lifetime=True, brand=True)
    if out is None:
        log("download patch failed: %s" % notes, log_path)
        return False
    tmp = dl + ".new"
    with open(tmp, "wb") as f:
        f.write(out)
    try:
        os.replace(tmp, dl)
        log("patched download file (%s)" % notes, log_path)
        return True
    except Exception as e:
        log("download patch replace failed: %s" % e, log_path)
        return False


def patch_installed(log_path=None):
    base = install_dir_from_state()
    newer = newer_installed(base)
    if newer:
        log("installed crack v%s is newer than this tool (v%s): keeping it. Download the new Installer from GitHub." % (newer, mc.CRACK_VERSION), log_path)
        return True
    bin_dir = os.path.join(base, "Bin")
    exe = os.path.join(bin_dir, "Madium.exe")
    dl = exe + ".download"
    if os.path.isfile(dl):
        _patch_download(dl, log_path)
    if not os.path.isfile(exe):
        return False
    try:
        data = open(exe, "rb").read()
    except Exception:
        return False
    v = mc.verify(data)
    if v["license_patched"] and v["lifetime_text"] and v["brand_text"] and v["version_text"] and v.get("crack_ui"):
        if _autopatch_missing_files(base):
            install_autopatch_files(base, log_path)
        return True
    out, notes = mc.build_full(data, lifetime=True, brand=True)
    if out is None and v["license_patched"]:
        rebuilt, rnote = mc.rebuild_from_original(data, exe)
        if rebuilt is not None:
            out, notes = rebuilt, rnote
    if out is None:
        log("patch failed: %s" % notes, log_path)
        return False
    try:
        if not v["license_patched"]:
            mc.backup_file(data, os.path.join(base, "AutoPatch", "backups"))
        new_hash = mc.apply_file(exe, out)
        log("patched %s -> %s (%s)" % (v["sha256"][:16], new_hash[:16], notes), log_path)
    except Exception as e:
        log("patch apply failed: %s" % e, log_path)
        return False
    install_autopatch_files(base, log_path)
    return True


def download_madium(log_path=None):
    import urllib.request
    req = urllib.request.Request(OFFICIAL_URL, headers={"User-Agent": "Madium"})
    with urllib.request.urlopen(req, timeout=120) as r:
        data = r.read()
    log("fallback: downloaded %d bytes" % len(data), log_path)
    return data


def make_shortcut(lnk_path, target, workdir, icon, desc="Open Madium"):
    ps = (
        "$s=(New-Object -ComObject WScript.Shell).CreateShortcut('%s');"
        "$s.TargetPath='%s';$s.WorkingDirectory='%s';$s.IconLocation='%s,0';$s.Description='%s';$s.Save()"
        % (lnk_path.replace("'", "''"), target.replace("'", "''"), workdir.replace("'", "''"),
           icon.replace("'", "''"), desc.replace("'", "''"))
    )
    subprocess.run(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps],
                   capture_output=True, creationflags=NO_WINDOW, timeout=30)


def fallback_install(tmp, log_path=None, base=None, shortcuts=True, autopatch=True):
    """Install Madium directly when the official installer did not install it."""
    base = base or DEFAULT_DIR
    try:
        data = download_madium(log_path)
    except Exception as e:
        log("fallback: download failed: %s" % e, log_path)
        return False
    if mc.sha256(data) not in ORIGINAL_SHAS:
        log("fallback: new version sha=%s" % mc.sha256(data)[:16], log_path)
    out, notes = mc.build_full(data, lifetime=True, brand=True)
    if out is None:
        log("fallback: patch failed: %s" % notes, log_path)
        return False
    bin_dir = os.path.join(base, "Bin")
    os.makedirs(bin_dir, exist_ok=True)
    exe = os.path.join(bin_dir, "Madium.exe")
    tmp_exe = exe + ".new"
    with open(tmp_exe, "wb") as f:
        f.write(out)
    try:
        os.replace(tmp_exe, exe)
    except Exception as e:
        log("fallback: write exe failed: %s" % e, log_path)
        return False
    _add_defender_exclusion(base)
    inst_dir = os.path.join(base, "Installer")
    os.makedirs(inst_dir, exist_ok=True)
    for name in ("MadiumInstaller.exe", "flutter_windows.dll", "native_assets.json"):
        src = os.path.join(tmp, name)
        if os.path.isfile(src):
            try:
                shutil.copyfile(src, os.path.join(inst_dir, name))
            except Exception as e:
                log("fallback: copy %s failed: %s" % (name, e), log_path)
    src_data = os.path.join(tmp, "data")
    if os.path.isdir(src_data):
        dst_data = os.path.join(inst_dir, "data")
        if os.path.isdir(dst_data):
            shutil.rmtree(dst_data, ignore_errors=True)
        try:
            shutil.copytree(src_data, dst_data)
        except Exception as e:
            log("fallback: copy data failed: %s" % e, log_path)
    state = {
        "softwareVersion": mc.app_build(out) or "4.1.3",
        "robloxVersion": "version-dad5a61e875c45b3",
        "installationComplete": True,
        "installLocation": base,
        "betaManifestId": None,
        "excludeFromDefender": True,
        "createStartMenuShortcut": True,
        "installerVersion": "1.1.2",
        "updatedAt": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
    }
    with open(os.path.join(inst_dir, "install-state.json"), "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)
    if shortcuts:
        try:
            launcher = os.path.join(inst_dir, "MadiumInstaller.exe")
            start = os.path.join(os.environ.get("APPDATA", ""), r"Microsoft\Windows\Start Menu\Programs\Madium.lnk")
            desk = os.path.join(os.environ.get("USERPROFILE", ""), "Desktop", "Madium.lnk")
            make_shortcut(start, launcher, inst_dir, launcher)
            make_shortcut(desk, launcher, inst_dir, launcher)
            log("fallback: shortcuts created", log_path)
        except Exception as e:
            log("fallback: shortcut warning: %s" % e, log_path)
    if autopatch:
        install_autopatch_files(base, log_path)
    log("fallback: installed %s sha=%s (%s)" % (exe, mc.sha256(out)[:16], notes), log_path)
    return True


def ask_fallback():
    try:
        import ctypes
        r = ctypes.windll.user32.MessageBoxW(
            None,
            "Madium was not installed by the official installer.\n\nInstall it directly now?",
            "Madium Setup",
            0x4 | 0x20,
        )
        return r == 6
    except Exception:
        return False


MANIFEST_URL = "https://165.245.199.89/manifest.json"
VERSION_URL = "https://165.245.199.89/endpoints/madiumversion"
ROBLOX_ROOTS = [
    r"C:\Program Files\Roblox\Versions",
    r"C:\Program Files (x86)\Roblox\Versions",
    os.path.join(os.environ.get("LOCALAPPDATA", ""), "Roblox", "Versions"),
    os.path.join(os.environ.get("LOCALAPPDATA", ""), "Fishstrap", "Versions"),
]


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


def _http_json(url, timeout=30):
    return json.loads(_http_get(url, timeout).decode("utf-8"))


def file_version(path):
    import ctypes
    import ctypes.wintypes as wt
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

    class VS_FIXEDFILEINFO(ctypes.Structure):
        _fields_ = [
            ("dwSignature", wt.DWORD), ("dwStrucVersion", wt.DWORD),
            ("dwFileVersionMS", wt.DWORD), ("dwFileVersionLS", wt.DWORD),
            ("dwProductVersionMS", wt.DWORD), ("dwProductVersionLS", wt.DWORD),
            ("dwFileFlagsMask", wt.DWORD), ("dwFileFlags", wt.DWORD),
            ("dwFileOS", wt.DWORD), ("dwFileType", wt.DWORD),
            ("dwFileSubtype", wt.DWORD), ("dwFileDateMS", wt.DWORD), ("dwFileDateLS", wt.DWORD),
        ]

    info = ctypes.cast(p, ctypes.POINTER(VS_FIXEDFILEINFO)).contents
    return "%d.%d.%d.%d" % (
        info.dwFileVersionMS >> 16, info.dwFileVersionMS & 0xffff,
        info.dwFileVersionLS >> 16, info.dwFileVersionLS & 0xffff,
    )


def roblox_running():
    try:
        r = subprocess.run(["tasklist", "/FI", "IMAGENAME eq RobloxPlayerBeta.exe", "/NH"],
                           capture_output=True, text=True, creationflags=NO_WINDOW, timeout=30)
        return "RobloxPlayerBeta.exe" in (r.stdout or "")
    except Exception:
        return False


def find_roblox_installs(supported_version, supported_folder, roots=None):
    found = []
    seen = set()
    for root in (roots or ROBLOX_ROOTS):
        if not root or not os.path.isdir(root):
            continue
        try:
            names = os.listdir(root)
        except Exception:
            continue
        for name in names:
            if not name.lower().startswith("version-"):
                continue
            folder = os.path.join(root, name)
            key = os.path.normcase(os.path.abspath(folder))
            if key in seen:
                continue
            exe = os.path.join(folder, "RobloxPlayerBeta.exe")
            dll = os.path.join(folder, "RobloxPlayerBeta.dll")
            if not (os.path.isfile(exe) and os.path.isfile(dll)):
                continue
            fv = file_version(exe)
            if fv == supported_version or name.lower() == supported_folder.lower():
                seen.add(key)
                found.append(folder)
    return found


def _write_atomic(path, data):
    tmp = path + ".new"
    with open(tmp, "wb") as f:
        f.write(data)
    os.replace(tmp, path)


def _set_protocol_handler(folder):
    import winreg
    exe = os.path.join(folder, "RobloxPlayerBeta.exe")
    cmd = '"%s" "%%1"' % exe
    try:
        with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, r"Software\Classes\roblox-player\shell\open\command",
                                0, winreg.KEY_SET_VALUE) as k:
            winreg.SetValueEx(k, "", 0, winreg.REG_SZ, cmd)
        return True
    except Exception:
        return False


def _add_defender_exclusion(folder):
    try:
        ps = "Add-MpPreference -ExclusionPath '%s' -ErrorAction SilentlyContinue" % folder.replace("'", "''")
        subprocess.run(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps],
                       capture_output=True, creationflags=NO_WINDOW, timeout=60)
    except Exception:
        pass


def _update_settings(install_path, log_path=None):
    cfg = os.path.join(install_dir_from_state(), "Config")
    p = os.path.join(cfg, "settings.json")
    try:
        os.makedirs(cfg, exist_ok=True)
        data = {}
        if os.path.isfile(p):
            try:
                data = json.load(open(p, encoding="utf-8"))
            except Exception:
                data = {}
        data["roblox.install_path"] = install_path
        data["roblox.auto_execute"] = True
        tmp = p + ".new"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)
        os.replace(tmp, p)
        return True
    except Exception as e:
        log("roblox: settings update failed: %s" % e, log_path)
        return False


def app_outdated(log_path=None):
    """True when the installed Madium app is older than this crack or its version is unknown
    (Roblox must not be touched yet)."""
    try:
        exe = os.path.join(install_dir_from_state(), "Bin", "Madium.exe")
        if not os.path.isfile(exe) or not hasattr(mc, "app_build"):
            return False
        ib = mc.app_build(open(exe, "rb").read())
        want = getattr(mc, "MADIUM_VERSION_FALLBACK", "")
        if not ib:
            log("roblox: unknown Madium app version; Roblox was not changed. Press Check for update in the Crack panel.", log_path)
            return True
        if want and ib != want:
            log("roblox: the Madium app is %s but this crack is for %s. Open Madium and update it first, then try again." % (ib, want), log_path)
            return True
    except Exception:
        pass
    return False


def _autopatch_mod():
    try:
        import madium_autopatch as ma
        return ma
    except Exception:
        pass
    p = _find_file("madium_autopatch.py")
    if not p:
        return None
    import importlib.util
    try:
        spec = importlib.util.spec_from_file_location("madium_autopatch_setup", p)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    except Exception:
        return None


def patch_roblox(log_path=None, roots=None, apply_system=True):
    """Install Madium's files + the proxy DLL into the supported Roblox build so the client attaches."""
    if apply_system and app_outdated(log_path):
        return False
    try:
        info = _http_json(VERSION_URL)
        versions = info.get("Versions", {})
        supported_version = versions.get("FileVersion", "")
        supported_folder = versions.get("Roblox", "")
    except Exception as e:
        log("roblox: version info failed: %s" % e, log_path)
        return False
    try:
        manifest = _http_json(MANIFEST_URL)
    except Exception as e:
        log("roblox: manifest failed: %s" % e, log_path)
        return False
    mversion = str(manifest.get("version", ""))
    files = {f["name"]: f for f in manifest.get("files", []) if f.get("name")}
    need = ("Madium.dll", "RobloxPlayerBeta.dll", "cache.bin")
    if not mversion or any(n not in files for n in need):
        log("roblox: manifest incomplete", log_path)
        return False
    installs = find_roblox_installs(supported_version, supported_folder, roots)
    if not installs:
        log("roblox: no supported Roblox install found (need %s)" % supported_version, log_path)
        return False
    ma = _autopatch_mod()
    if ma is None:
        log("roblox: madium_autopatch.py not found", log_path)
        return False
    if apply_system and roblox_running():
        log("roblox: Roblox is open; close it and try again", log_path)
        return False
    payload = {}
    for n in need:
        try:
            data = _http_get(files[n]["url"], 180)
        except Exception as e:
            log("roblox: download %s failed: %s" % (n, e), log_path)
            return False
        if mc.sha256(data) != files[n].get("sha256"):
            log("roblox: sha mismatch for %s" % n, log_path)
            return False
        payload[n] = data
    patched = []
    for folder in installs:
        try:
            if ma._roblox_patched(folder, mversion, files):
                log("roblox: already patched %s" % folder, log_path)
                patched.append(folder)
                continue
            old = os.path.join(folder, "RobloxPlayerBeta_old.dll")
            dll = os.path.join(folder, "RobloxPlayerBeta.dll")
            if not os.path.isfile(old):
                cur_dll = open(dll, "rb").read() if os.path.isfile(dll) else b""
                if mc.sha256(cur_dll) == files["RobloxPlayerBeta.dll"].get("sha256"):
                    log("roblox: %s has no original backup, skipping" % folder, log_path)
                    continue
            ma._roblox_patch_folder(folder, mversion, files, payload)
            log("roblox: patched %s (%s)" % (folder, mversion), log_path)
            patched.append(folder)
        except Exception as e:
            log("roblox: patch %s failed: %s" % (folder, e), log_path)
    if not patched:
        return False
    if not apply_system:
        log("roblox: patched %d folder(s) (test mode)" % len(patched), log_path)
        return True
    target = None
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Classes\roblox-player\shell\open\command") as k:
            cur_cmd, _ = winreg.QueryValueEx(k, "")
        for folder in patched:
            if os.path.normcase(folder) in os.path.normcase(cur_cmd):
                target = folder
                break
    except Exception:
        pass
    if target is None:
        target = patched[0]
    _set_protocol_handler(target)
    for folder in patched:
        _add_defender_exclusion(folder)
    _add_defender_exclusion(install_dir_from_state())
    _update_settings(target, log_path)
    log("roblox: ready (%s)" % target, log_path)
    return True


def _ver_tuple(v):
    try:
        return tuple(int(x) for x in str(v).split("."))
    except Exception:
        return ()


def trim_old_versions(log_path=None, roots=None, dry_run=False, check_running=True):
    """Delete Roblox version folders older than the supported build. Returns (removed, freed_bytes)."""
    if check_running and roblox_running():
        log("trim: Roblox is open, old versions were not removed", log_path)
        return 0, 0
    try:
        info = _http_json(VERSION_URL)
        versions = info.get("Versions", {})
        sup_fv = versions.get("FileVersion", "")
        sup_folder = versions.get("Roblox", "")
    except Exception as e:
        log("trim: version info failed: %s" % e, log_path)
        return 0, 0
    st = _ver_tuple(sup_fv)
    if not st:
        return 0, 0
    removed, freed = 0, 0
    for root in (roots if roots is not None else ROBLOX_ROOTS):
        try:
            names = sorted(os.listdir(root))
        except Exception:
            continue
        for name in names:
            if not name.startswith("version-") or name == sup_folder:
                continue
            folder = os.path.join(root, name)
            exe = os.path.join(folder, "RobloxPlayerBeta.exe")
            if not os.path.isfile(exe):
                continue
            fv = file_version(exe)
            vt = _ver_tuple(fv)
            if not vt or vt >= st:
                continue
            size = 0
            for dp, dn, fn in os.walk(folder):
                for f in fn:
                    try:
                        size += os.path.getsize(os.path.join(dp, f))
                    except Exception:
                        pass
            if dry_run:
                log("trim: would remove %s (%s, %.1f MB)" % (name, fv, size / 1048576.0), log_path)
                removed += 1
                freed += size
                continue
            try:
                shutil.rmtree(folder)
                log("trim: removed old Roblox %s (%s), freed %.1f MB" % (name, fv, size / 1048576.0), log_path)
                removed += 1
                freed += size
            except Exception as e:
                log("trim: could not remove %s: %s" % (name, e), log_path)
    return removed, freed


def fallback_test():
    args = sys.argv
    out = args[args.index("--result-out") + 1] if "--result-out" in args else None
    base = args[args.index("--dir") + 1] if "--dir" in args else None
    tmp = os.path.join(tempfile.gettempdir(), "MadiumSetup-fbtest-%d" % os.getpid())
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(tmp, exist_ok=True)
    log_path = os.path.join(tmp, "setup.log")
    try:
        with zipfile.ZipFile(resource_path("official_app.zip")) as z:
            z.extractall(tmp)
        ok = fallback_install(tmp, log_path, base=base,
                              shortcuts="--no-shortcuts" not in args,
                              autopatch="--no-autopatch" not in args)
        res = {"ok": ok, "log": open(log_path, encoding="utf-8").read() if os.path.isfile(log_path) else ""}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if out:
        with open(out, "w", encoding="utf-8") as f:
            json.dump(res, f, indent=2)


def roblox_test():
    args = sys.argv
    out = args[args.index("--result-out") + 1] if "--result-out" in args else None
    base = args[args.index("--dir") + 1] if "--dir" in args else None
    tmp = os.path.join(tempfile.gettempdir(), "MadiumSetup-rbtest-%d" % os.getpid())
    os.makedirs(tmp, exist_ok=True)
    log_path = os.path.join(tmp, "roblox.log")
    res = {"ok": False, "log": ""}
    try:
        roots = [os.path.join(base, "Versions")] if base else None
        res["ok"] = patch_roblox(log_path, roots=roots, apply_system=False)
    finally:
        res["log"] = open(log_path, encoding="utf-8").read() if os.path.isfile(log_path) else ""
        shutil.rmtree(tmp, ignore_errors=True)
    if out:
        with open(out, "w", encoding="utf-8") as f:
            json.dump(res, f, indent=2)


def selftest():
    out = None
    if "--selftest-out" in sys.argv:
        out = sys.argv[sys.argv.index("--selftest-out") + 1]
    tmp = os.path.join(tempfile.gettempdir(), "MadiumSetup-selftest")
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(tmp, exist_ok=True)
    with zipfile.ZipFile(resource_path("official_app.zip")) as z:
        z.extractall(tmp)
    appso = os.path.join(tmp, "data", "app.so")
    res = {
        "files": sorted(os.listdir(tmp)),
        "installer": os.path.isfile(os.path.join(tmp, "MadiumInstaller.exe")),
        "appso_size": os.path.getsize(appso) if os.path.isfile(appso) else 0,
        "autopatch": os.path.isfile(resource_path("madium_autopatch.py")),
        "core": os.path.isfile(resource_path("madium_core.py")),
        "autopatch_exe": os.path.isfile(resource_path("MadiumAutoPatch.exe")),
    }
    if out:
        with open(out, "w", encoding="utf-8") as f:
            json.dump(res, f)
    shutil.rmtree(tmp, ignore_errors=True)


def main():
    if "--selftest" in sys.argv:
        selftest()
        return
    if "--fallback-test" in sys.argv:
        fallback_test()
        return
    if "--roblox-test" in sys.argv:
        roblox_test()
        return
    tmp = os.path.join(tempfile.gettempdir(), "MadiumSetup-%d" % os.getpid())
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(tmp, exist_ok=True)
    log_path = os.path.join(tmp, "setup.log")
    try:
        with zipfile.ZipFile(resource_path("official_app.zip")) as z:
            z.extractall(tmp)
        installer = os.path.join(tmp, "MadiumInstaller.exe")
        proc = subprocess.Popen([installer], cwd=tmp, env=_child_env(), close_fds=True)
        done = threading.Event()

        def watch():
            while not done.is_set():
                try:
                    patch_installed(log_path)
                except Exception as e:
                    log("watch err: %s" % e, log_path)
                done.wait(0.25)

        t = threading.Thread(target=watch, daemon=True)
        t.start()
        proc.wait()
        done.set()
        time.sleep(0.5)
        installed = patch_installed(log_path)
        if installed and "--no-autopatch" not in sys.argv:
            try:
                install_autopatch_files(install_dir_from_state(), log_path)
            except Exception as e:
                log("autopatch copy error: %s" % e, log_path)
        exe = os.path.join(install_dir_from_state(), "Bin", "Madium.exe")
        if not installed and not os.path.isfile(exe) and "--no-fallback" not in sys.argv:
            if ask_fallback():
                fallback_install(tmp, log_path)
        if "--no-roblox" not in sys.argv:
            try:
                patch_roblox(log_path)
            except Exception as e:
                log("roblox: error: %s" % e, log_path)
    finally:
        try:
            shutil.rmtree(tmp, ignore_errors=True)
        except Exception:
            pass


if __name__ == "__main__":
    main()
