#!/usr/bin/env python3
"""Madium Patcher: one-click lifetime patch for Madium.

GUI: double-click MadiumPatcher.exe.
CLI: MadiumPatcherCLI.exe --cli [--exe PATH] [--no-lifetime] [--autopatch] [--restore [PATH]] [--status] [--json]
"""
import datetime
import json
import os
import shutil
import subprocess
import sys
import threading

import madium_core as mc

APP_TITLE = "Madium Patcher"
NO_WINDOW = 0x08000000
AUTOPATCH_TASK = "MadiumAutoPatch"
DEFAULT_BACKUP_DIR = os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])), "backups")
MANIFEST_URL = "https://github.com/ezurinho/madium-crack/releases/latest/download/version.json"


def _ver_tuple(v):
    try:
        return tuple(int(x) for x in str(v).split("."))
    except Exception:
        return (0,)


def installed_crack_version(base):
    try:
        with open(os.path.join(base, "AutoPatch", "crack_version.json"), "r", encoding="utf-8") as f:
            return str(json.load(f).get("version") or "")
    except Exception:
        return ""


def newer_installed(base):
    iv = installed_crack_version(base)
    if iv and _ver_tuple(iv) > _ver_tuple(mc.CRACK_VERSION):
        return iv
    return ""


def find_madium(explicit=None):
    candidates = []
    if explicit:
        candidates.append(explicit)
    candidates.append(mc.DEFAULT_EXE)
    local = os.environ.get("LOCALAPPDATA", "")
    if local:
        candidates.append(os.path.join(local, "Madium", "Bin", "Madium.exe"))
    for c in candidates:
        if c and os.path.isfile(c):
            return c
    return None


def install_dir_for(exe_path):
    bin_dir = os.path.dirname(os.path.abspath(exe_path))
    if os.path.basename(bin_dir).lower() == "bin":
        return os.path.dirname(bin_dir)
    return bin_dir


def _find_resource(name):
    cands = []
    base = getattr(sys, "_MEIPASS", None)
    if base:
        cands.append(os.path.join(base, name))
    here = os.path.dirname(os.path.abspath(sys.argv[0]))
    parent = os.path.dirname(here)
    cands += [
        os.path.join(here, name),
        os.path.join(here, "AutoPatch", name),
        os.path.join(parent, name),
        os.path.join(parent, "patcher", name),
        os.path.join(parent, "original_installer", "dist_ap", name),
    ]
    for c in cands:
        if os.path.isfile(c):
            return c
    return None


def find_pythonw():
    cands = [
        r"C:\Program Files\Python314\pythonw.exe",
        os.path.join(os.path.dirname(sys.executable), "pythonw.exe"),
    ]
    for name in ("pythonw", "python"):
        w = shutil.which(name)
        if w:
            cands.append(os.path.join(os.path.dirname(w), "pythonw.exe"))
    for c in cands:
        if c and os.path.isfile(c):
            return c
    return None


def _xml_escape(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def _task_xml(task_name, command, arguments, user):
    now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
    return (
        '<?xml version="1.0" encoding="UTF-16"?>\n'
        '<Task version="1.2" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">\n'
        '  <RegistrationInfo>\n'
        '    <Date>%s</Date>\n'
        '    <Author>%s</Author>\n'
        '    <URI>\\%s</URI>\n'
        '  </RegistrationInfo>\n'
        '  <Principals>\n'
        '    <Principal id="Author">\n'
        '      <UserId>%s</UserId>\n'
        '      <LogonType>InteractiveToken</LogonType>\n'
        '    </Principal>\n'
        '  </Principals>\n'
        '  <Settings>\n'
        '    <DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>\n'
        '    <StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>\n'
        '    <MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>\n'
        '    <IdleSettings>\n'
        '      <Duration>PT10M</Duration>\n'
        '      <WaitTimeout>PT1H</WaitTimeout>\n'
        '      <StopOnIdleEnd>false</StopOnIdleEnd>\n'
        '      <RestartOnIdle>false</RestartOnIdle>\n'
        '    </IdleSettings>\n'
        '    <ExecutionTimeLimit>PT0S</ExecutionTimeLimit>\n'
        '  </Settings>\n'
        '  <Triggers>\n'
        '    <TimeTrigger>\n'
        '      <StartBoundary>%s</StartBoundary>\n'
        '      <Repetition>\n'
        '        <Interval>PT2M</Interval>\n'
        '        <StopAtDurationEnd>false</StopAtDurationEnd>\n'
        '      </Repetition>\n'
        '    </TimeTrigger>\n'
        '    <LogonTrigger>\n'
        '      <Enabled>true</Enabled>\n'
        '    </LogonTrigger>\n'
        '  </Triggers>\n'
        '  <Actions Context="Author">\n'
        '    <Exec>\n'
        '      <Command>%s</Command>\n'
        '      <Arguments>%s</Arguments>\n'
        '    </Exec>\n'
        '  </Actions>\n'
        '</Task>\n'
    ) % (now, user, task_name, user, now, _xml_escape(command), _xml_escape(arguments))


def _roblox_status():
    """Patch state of the Roblox install saved in Madium settings."""
    out = {"path": None, "patched": False, "version": None}
    try:
        cfg = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Madium", "Config", "settings.json")
        path = None
        if os.path.isfile(cfg):
            try:
                path = json.load(open(cfg, encoding="utf-8")).get("roblox.install_path")
            except Exception:
                path = None
        if not path:
            return out
        out["path"] = path
        ver = os.path.join(path, "Madium.version")
        if os.path.isfile(ver):
            out["version"] = open(ver, "r", encoding="utf-8", errors="replace").read().strip()
        out["patched"] = os.path.isfile(os.path.join(path, "Madium.dll")) and os.path.isfile(ver)
    except Exception as e:
        out["error"] = str(e)
    return out


def autopatch_status(exe_path=None):
    res = {"installed": False}
    try:
        r = subprocess.run(["schtasks", "/Query", "/TN", AUTOPATCH_TASK],
                           capture_output=True, creationflags=NO_WINDOW, timeout=30)
        res["installed"] = r.returncode == 0
    except Exception as e:
        res["error"] = str(e)
    try:
        r = subprocess.run(["tasklist", "/FI", "IMAGENAME eq MadiumAutoPatch.exe", "/NH"],
                           capture_output=True, text=True, creationflags=NO_WINDOW, timeout=30)
        res["watcher_running"] = "MadiumAutoPatch.exe" in (r.stdout or "")
    except Exception:
        res["watcher_running"] = False
    base = install_dir_for(exe_path) if exe_path else None
    if base:
        ap = os.path.join(base, "AutoPatch")
        try:
            res["crack_version"] = json.load(open(os.path.join(ap, "crack_version.json"), encoding="utf-8")).get("version")
        except Exception:
            res["crack_version"] = None
        try:
            res["log_tail"] = open(os.path.join(ap, "autopatch.log"), encoding="utf-8", errors="replace").read().splitlines()[-3:]
        except Exception:
            res["log_tail"] = []
    res["roblox"] = _roblox_status()
    return res


def _download_resource(name, dest, log=print):
    """Fetch a missing AutoPatch file from the latest release manifest and check its sha256."""
    try:
        import ssl
        import urllib.request
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        req = urllib.request.Request(MANIFEST_URL, headers={"User-Agent": "MadiumPatcher"})
        with urllib.request.urlopen(req, timeout=20, context=ctx) as r:
            man = json.loads(r.read().decode("utf-8"))
        info = (man.get("files") or {}).get(name)
        if not info or not info.get("url") or not info.get("sha256"):
            return False
        req2 = urllib.request.Request(info["url"], headers={"User-Agent": "MadiumPatcher"})
        with urllib.request.urlopen(req2, timeout=120, context=ctx) as r:
            data = r.read()
        if mc.sha256(data) != info["sha256"]:
            log("Auto-update warning: sha mismatch for %s" % name)
            return False
        tmp = dest + ".new"
        with open(tmp, "wb") as f:
            f.write(data)
        os.replace(tmp, dest)
        return True
    except Exception as e:
        log("Auto-update warning: download %s failed: %s" % (name, e))
        return False


def setup_autopatch(exe_path, log=print):
    """Install the hidden MadiumAutoPatch task + watcher for this Madium.exe."""
    exe_path = os.path.abspath(exe_path)
    base = install_dir_for(exe_path)
    ap_dir = os.path.join(base, "AutoPatch")
    os.makedirs(ap_dir, exist_ok=True)
    copied = []
    newer = newer_installed(base)
    if newer:
        log("Auto-update: installed crack v%s is newer than this Patcher (v%s); keeping the installed files" % (newer, mc.CRACK_VERSION))
    for name in ("madium_autopatch.py", "madium_core.py", "MadiumAutoPatch.exe"):
        dst = os.path.join(ap_dir, name)
        if newer and os.path.isfile(dst):
            continue
        src = _find_resource(name)
        if src and os.path.abspath(src) != os.path.abspath(dst):
            try:
                shutil.copyfile(src, dst)
                copied.append(name)
            except Exception as e:
                log("Auto-update warning: copy %s failed: %s" % (name, e))
        elif not src and not os.path.isfile(dst):
            if _download_resource(name, dst, log):
                copied.append(name)
    frozen = os.path.join(ap_dir, "MadiumAutoPatch.exe")
    user = "%s\\%s" % (os.environ.get("USERDOMAIN", ""), os.environ.get("USERNAME", ""))
    xml_path = os.path.join(ap_dir, "madium-autopatch-task.xml")
    if os.path.isfile(frozen):
        args = '--exe "%s"' % exe_path
        with open(xml_path, "w", encoding="utf-16") as f:
            f.write(_task_xml(AUTOPATCH_TASK, frozen, args, user))
        r = subprocess.run(["schtasks", "/Create", "/TN", AUTOPATCH_TASK, "/XML", xml_path, "/F"],
                           capture_output=True, creationflags=NO_WINDOW, timeout=60)
        if r.returncode != 0:
            msg = (r.stderr or r.stdout).decode("utf-8", "replace").strip()
            log("Auto-update warning: task register failed (%s)" % msg)
            return {"ok": False, "error": "schtasks create failed"}
        try:
            subprocess.Popen([frozen, "--exe", exe_path], creationflags=NO_WINDOW)
        except Exception as e:
            log("Auto-update warning: watcher start failed: %s" % e)
        log("Auto-update: task %s registered (every 2 min + at logon), watcher started" % AUTOPATCH_TASK)
        return {"ok": True, "task": AUTOPATCH_TASK, "exe": frozen, "copied": copied}
    script = os.path.join(ap_dir, "madium_autopatch.py")
    pythonw = find_pythonw()
    if not pythonw or not os.path.isfile(script):
        log("Auto-update warning: MadiumAutoPatch.exe and pythonw are missing")
        return {"ok": False, "error": "no frozen autopatch and no pythonw"}
    vbs = os.path.join(ap_dir, "madium-autopatch.vbs")
    with open(vbs, "w", encoding="utf-8") as f:
        f.write('Set sh = CreateObject("WScript.Shell")\r\n')
        f.write('sh.Run """%s"" ""%s"" --exe ""%s""", 0, False\r\n' % (pythonw, script, exe_path))
    with open(xml_path, "w", encoding="utf-16") as f:
        f.write(_task_xml(AUTOPATCH_TASK, "wscript.exe", '//nologo "%s"' % vbs, user))
    r = subprocess.run(["schtasks", "/Create", "/TN", AUTOPATCH_TASK, "/XML", xml_path, "/F"],
                       capture_output=True, creationflags=NO_WINDOW, timeout=60)
    if r.returncode != 0:
        log("Auto-update warning: task register failed")
        return {"ok": False, "error": "schtasks create failed"}
    try:
        subprocess.run(["wscript.exe", "//nologo", vbs], creationflags=NO_WINDOW, timeout=30)
    except Exception as e:
        log("Auto-update warning: watcher start failed: %s" % e)
    log("Auto-update: task %s registered (every 2 min + at logon), watcher started" % AUTOPATCH_TASK)
    return {"ok": True, "task": AUTOPATCH_TASK, "vbs": vbs, "copied": copied}


def find_backups(exe_path, backup_dir=None):
    dirs = []
    if backup_dir:
        dirs.append(backup_dir)
    dirs.append(DEFAULT_BACKUP_DIR)
    dirs.append(os.path.join(install_dir_for(exe_path), "AutoPatch", "backups"))
    found = []
    for d in dirs:
        if not os.path.isdir(d):
            continue
        for name in os.listdir(d):
            if name.lower().endswith(".exe.orig"):
                p = os.path.join(d, name)
                try:
                    found.append((os.path.getmtime(p), p))
                except Exception:
                    pass
    found.sort(reverse=True)
    return [p for _, p in found]


def restore_backup(exe_path, backup_path=None, backup_dir=None, log=print):
    """Put the original Madium.exe back from a backup."""
    if backup_path:
        cands = [backup_path]
    else:
        cands = find_backups(exe_path, backup_dir)
    if not cands:
        log("Restore: no backup found")
        return {"ok": False, "error": "no backup found"}
    src = cands[0]
    try:
        data = open(src, "rb").read()
    except Exception as e:
        log("Restore: cannot read %s: %s" % (src, e))
        return {"ok": False, "error": str(e)}
    v = mc.verify(data)
    if not v.get("pe_valid") or v["license_patched"] or v["lifetime_text"] or v["brand_text"] or v["version_text"]:
        log("Restore: %s is not an original Madium.exe" % src)
        return {"ok": False, "error": "backup is not original"}
    try:
        new_hash = mc.apply_file(exe_path, data)
    except Exception as e:
        log("Restore: apply failed: %s" % e)
        return {"ok": False, "error": str(e)}
    log("Restored original: %s -> %s (sha %s)" % (src, exe_path, new_hash[:16]))
    return {"ok": True, "restored": src, "sha256": new_hash}


def patch(exe_path, lifetime=True, backup_dir=None, log=print):
    backup_dir = backup_dir or DEFAULT_BACKUP_DIR
    data = open(exe_path, "rb").read()
    before = mc.verify(data)
    log("Madium: %s" % exe_path)
    log("Before: sha=%s license=%s lifetime_text=%s brand_text=%s version_text=%s" % (before["sha256"][:16], before["license_patched"], before["lifetime_text"], before["brand_text"], before["version_text"]))
    if before["license_patched"] and (not lifetime or before["lifetime_text"]) and before["brand_text"] and before["version_text"] and before.get("crack_ui"):
        log("Already patched. Nothing to do.")
        return {"ok": True, "changed": False, "before": before, "after": before}
    out, notes = mc.build_full(data, lifetime=lifetime, brand=True)
    if out is None and before["license_patched"]:
        rebuilt, rnote = mc.rebuild_from_original(data, exe_path)
        if rebuilt is not None:
            out, notes = rebuilt, rnote
    if out is None:
        log("FAILED: %s" % notes)
        return {"ok": False, "error": notes, "before": before}
    log("Patch: %s" % notes)
    bk = mc.backup_file(data, backup_dir) if not before["license_patched"] else None
    if bk:
        log("Backup: %s" % bk)
    new_hash = mc.apply_file(exe_path, out)
    after = mc.verify(open(exe_path, "rb").read())
    ok = after["license_patched"] and (not lifetime or after["lifetime_text"]) and after["brand_text"] and after["version_text"] and after.get("crack_ui") and after["sha256"] == new_hash
    log("After: sha=%s license=%s lifetime_text=%s brand_text=%s version_text=%s" % (after["sha256"][:16], after["license_patched"], after["lifetime_text"], after["brand_text"], after["version_text"]))
    log("Result: %s" % ("OK - Madium is patched for lifetime" if ok else "FAILED verification"))
    return {"ok": ok, "changed": True, "before": before, "after": after, "backup": bk, "notes": notes}


def run_cli(argv):
    exe = None
    lifetime = True
    as_json = False
    do_autopatch = False
    do_status = False
    do_restore = False
    restore_path = None
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--exe" and i + 1 < len(argv):
            exe = argv[i + 1]
            i += 2
            continue
        if a == "--restore":
            do_restore = True
            if i + 1 < len(argv) and not argv[i + 1].startswith("--"):
                restore_path = argv[i + 1]
                i += 2
                continue
        if a == "--no-lifetime":
            lifetime = False
        elif a == "--autopatch":
            do_autopatch = True
        elif a == "--status":
            do_status = True
        elif a == "--json":
            as_json = True
        i += 1
    path = find_madium(exe)
    lines = []
    if do_status:
        res = {"ok": True, "exe": path, "autopatch": autopatch_status(path)}
        if path:
            res["verify"] = mc.verify(open(path, "rb").read())
    elif not path:
        res = {"ok": False, "error": "Madium.exe not found"}
    elif do_restore:
        res = restore_backup(path, backup_path=restore_path, log=lines.append)
    else:
        res = patch(path, lifetime=lifetime, log=lines.append)
        if res.get("ok") and do_autopatch:
            res["autopatch"] = setup_autopatch(path, log=lines.append)
    res["log"] = lines
    if as_json:
        print(json.dumps(res, indent=2))
    else:
        for line in lines:
            print(line)
        if not res.get("ok"):
            print("ERROR: %s" % res.get("error", "unknown"))
    return 0 if res.get("ok") else 1


def run_gui():
    import tkinter as tk
    from tkinter import filedialog, messagebox

    BG = "#f4f5f7"
    CARD = "#ffffff"
    FG = "#1c1f24"
    MUTED = "#5b6470"
    ACCENT = "#2563eb"
    OK = "#15803d"
    BAD = "#b91c1c"

    root = tk.Tk()
    root.title(APP_TITLE)
    root.configure(bg=BG)
    root.geometry("580x470")
    root.minsize(540, 430)

    state = {"path": find_madium()}

    header = tk.Frame(root, bg=BG)
    header.pack(fill="x", padx=18, pady=(16, 6))
    tk.Label(header, text="Madium Patcher", font=("Segoe UI", 16, "bold"), bg=BG, fg=FG).pack(anchor="w")
    tk.Label(header, text="Lifetime license patch + Lifetime account text · made by Ezur746", font=("Segoe UI", 9), bg=BG, fg=MUTED).pack(anchor="w")

    card = tk.Frame(root, bg=CARD, highlightbackground="#d9dde3", highlightthickness=1)
    card.pack(fill="x", padx=18, pady=8)
    path_lbl = tk.Label(card, text="", font=("Segoe UI", 9), bg=CARD, fg=FG, anchor="w", justify="left")
    path_lbl.pack(fill="x", padx=12, pady=(10, 2))
    status_lbl = tk.Label(card, text="", font=("Segoe UI", 10, "bold"), bg=CARD, fg=MUTED, anchor="w")
    status_lbl.pack(fill="x", padx=12, pady=(0, 2))
    auto_lbl = tk.Label(card, text="", font=("Segoe UI", 9), bg=CARD, fg=MUTED, anchor="w")
    auto_lbl.pack(fill="x", padx=12, pady=(0, 10))

    btns = tk.Frame(root, bg=BG)
    btns.pack(fill="x", padx=18, pady=(2, 4))
    patch_btn = tk.Button(btns, text="Patch Madium", font=("Segoe UI", 10, "bold"), bg=ACCENT, fg="#ffffff",
                          activebackground="#1d4ed8", activeforeground="#ffffff", relief="flat", padx=16, pady=8, cursor="hand2")
    patch_btn.pack(side="left")
    verify_btn = tk.Button(btns, text="Verify", font=("Segoe UI", 10), bg="#e5e7eb", fg=FG,
                           activebackground="#d1d5db", relief="flat", padx=14, pady=8, cursor="hand2")
    verify_btn.pack(side="left", padx=(8, 0))
    browse_btn = tk.Button(btns, text="Browse...", font=("Segoe UI", 10), bg="#e5e7eb", fg=FG,
                           activebackground="#d1d5db", relief="flat", padx=14, pady=8, cursor="hand2")
    browse_btn.pack(side="left", padx=(8, 0))

    btns2 = tk.Frame(root, bg=BG)
    btns2.pack(fill="x", padx=18, pady=(0, 8))
    auto_btn = tk.Button(btns2, text="Turn on auto-update", font=("Segoe UI", 10), bg="#e5e7eb", fg=FG,
                         activebackground="#d1d5db", relief="flat", padx=14, pady=7, cursor="hand2")
    auto_btn.pack(side="left")
    restore_btn = tk.Button(btns2, text="Restore backup", font=("Segoe UI", 10), bg="#e5e7eb", fg=FG,
                            activebackground="#d1d5db", relief="flat", padx=14, pady=7, cursor="hand2")
    restore_btn.pack(side="left", padx=(8, 0))

    log_box = tk.Text(root, height=10, font=("Consolas", 9), bg=CARD, fg=FG, relief="flat",
                      highlightbackground="#d9dde3", highlightthickness=1, wrap="word")
    log_box.pack(fill="both", expand=True, padx=18, pady=(0, 14))
    log_box.configure(state="disabled")

    def log(msg):
        log_box.configure(state="normal")
        log_box.insert("end", msg + "\n")
        log_box.see("end")
        log_box.configure(state="disabled")

    def refresh():
        p = state["path"]
        if not p or not os.path.isfile(p):
            path_lbl.configure(text="Madium.exe not found")
            status_lbl.configure(text="Not found", fg=BAD)
            auto_lbl.configure(text="")
            return
        path_lbl.configure(text=p)
        try:
            v = mc.verify(open(p, "rb").read())
        except Exception as e:
            status_lbl.configure(text="Read error: %s" % e, fg=BAD)
            return
        if v["license_patched"] and v["lifetime_text"] and v["brand_text"] and v["version_text"] and v.get("crack_ui"):
            status_lbl.configure(text="Patched for lifetime (Lifetime text + brand + version on) - sha %s" % v["sha256"][:12], fg=OK)
        elif v["license_patched"]:
            status_lbl.configure(text="License patched, text/brand/version patch missing - sha %s" % v["sha256"][:12], fg=MUTED)
        else:
            status_lbl.configure(text="Not patched - sha %s" % v["sha256"][:12], fg=BAD)
        st = autopatch_status(p)
        if st.get("installed"):
            parts = ["Auto-update: on (task every 2 min + at logon)"]
            if st.get("watcher_running"):
                parts.append("watcher running")
            if st.get("crack_version"):
                parts.append("crack v%s" % st["crack_version"])
            rb = st.get("roblox") or {}
            if rb.get("patched"):
                parts.append("Roblox patched %s" % (rb.get("version") or ""))
            elif rb.get("path"):
                parts.append("Roblox not patched")
            auto_lbl.configure(text=" | ".join(parts), fg=OK)
        else:
            auto_lbl.configure(text="Auto-update: off - click Turn on auto-update", fg=MUTED)

    def do_patch():
        p = state["path"]
        if not p or not os.path.isfile(p):
            log("Madium.exe not found. Use Browse... to pick it.")
            return
        patch_btn.configure(state="disabled")
        log("--- Patching ---")

        def work():
            try:
                res = patch(p, lifetime=True, log=log)
            except Exception as e:
                res = {"ok": False, "error": str(e)}
                log("ERROR: %s" % e)
            root.after(0, lambda: done(res))

        threading.Thread(target=work, daemon=True).start()

    def done(res):
        patch_btn.configure(state="normal")
        refresh()
        if res.get("ok"):
            log("Done. Restart Madium to see the change.")

    def do_verify():
        p = state["path"]
        if not p or not os.path.isfile(p):
            log("Madium.exe not found.")
            return
        v = mc.verify(open(p, "rb").read())
        log("Verify: sha=%s license=%s lifetime_text=%s brand_text=%s version_text=%s crack_ui=%s" % (v["sha256"], v["license_patched"], v["lifetime_text"], v["brand_text"], v["version_text"], v.get("crack_ui")))
        refresh()

    def do_browse():
        p = filedialog.askopenfilename(title="Select Madium.exe", filetypes=[("Madium.exe", "Madium.exe"), ("Executable", "*.exe")])
        if p:
            state["path"] = p
            refresh()
            log("Selected: %s" % p)

    def do_autopatch():
        p = state["path"]
        if not p or not os.path.isfile(p):
            log("Madium.exe not found. Use Browse... to pick it.")
            return
        auto_btn.configure(state="disabled")
        log("--- Auto-update ---")

        def work():
            try:
                res = setup_autopatch(p, log=log)
            except Exception as e:
                res = {"ok": False, "error": str(e)}
                log("ERROR: %s" % e)
            root.after(0, lambda: auto_done(res))

        threading.Thread(target=work, daemon=True).start()

    def auto_done(res):
        auto_btn.configure(state="normal")
        refresh()

    def do_restore():
        p = state["path"]
        if not p or not os.path.isfile(p):
            log("Madium.exe not found. Use Browse... to pick it.")
            return
        backups = find_backups(p)
        if not backups:
            log("Restore: no backup found in backups\\")
            return
        if not messagebox.askyesno(APP_TITLE, "Put the original Madium.exe back?\n\n%s" % backups[0]):
            return
        log("--- Restoring backup ---")
        res = restore_backup(p, backup_path=backups[0], log=log)
        refresh()

    patch_btn.configure(command=do_patch)
    verify_btn.configure(command=do_verify)
    browse_btn.configure(command=do_browse)
    auto_btn.configure(command=do_autopatch)
    restore_btn.configure(command=do_restore)

    refresh()
    if state["path"]:
        log("Ready. Click Patch Madium.")
    else:
        log("Madium.exe not found. Use Browse... to pick it.")
    root.mainloop()


if __name__ == "__main__":
    if "--cli" in sys.argv or "--json" in sys.argv or "--exe" in sys.argv or "--status" in sys.argv or "--restore" in sys.argv or "--autopatch" in sys.argv:
        sys.exit(run_cli(sys.argv[1:]))
    run_gui()
