#!/usr/bin/env python3
"""Arreglar Madium: one click fix for Madium showing "connecting".

Closes Roblox and Madium, re-applies the Madium files to the Roblox build,
fixes the roblox-player handler, the Madium settings and the Defender
exclusions, and opens Madium again.
"""
import os
import subprocess
import sys
import threading
import time

import madium_core as mc
import MadiumOfficialSetup as setup

NO_WINDOW = 0x08000000
TITLE = "Arreglar Madium"
LOG_PATH = os.path.join(setup.DEFAULT_DIR, "AutoPatch", "fix.log")


def log(msg):
    try:
        os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + msg + "\n")
    except Exception:
        pass


def _running(name):
    try:
        r = subprocess.run(["tasklist", "/FI", "IMAGENAME eq " + name, "/NH"], capture_output=True, text=True, creationflags=NO_WINDOW, timeout=30)
        return name.lower() in (r.stdout or "").lower()
    except Exception:
        return False


def kill(name):
    for _ in range(4):
        try:
            subprocess.run(["taskkill", "/IM", name, "/F"], capture_output=True, creationflags=NO_WINDOW, timeout=30)
        except Exception:
            pass
        if not _running(name):
            return True
        time.sleep(1.0)
    return not _running(name)


def close_apps(logf=None):
    ok = True
    for name in ("RobloxPlayerBeta.exe", "RobloxCrashHandler.exe", "Madium.exe"):
        if not kill(name):
            ok = False
            if logf:
                logf("Could not close %s. Close it in Task Manager and run this again." % name)
    time.sleep(1.0)
    return ok


def madium_exe():
    return os.path.join(setup.install_dir_from_state(), "Bin", "Madium.exe")


def ensure_madium(logf, sandbox=None):
    exe = os.path.join(sandbox, "Bin", "Madium.exe") if sandbox else madium_exe()
    if os.path.isfile(exe):
        try:
            v = mc.verify(open(exe, "rb").read())
        except Exception:
            v = None
        if v and v["license_patched"] and v["lifetime_text"] and v["brand_text"] and v["version_text"] and v.get("crack_ui"):
            logf("Madium is already patched.")
        else:
            logf("Patching Madium...")
            if not setup.patch_installed(LOG_PATH):
                logf("Could not patch Madium.exe.")
                return False
    else:
        logf("Madium is not installed. Downloading Madium...")
        try:
            data = setup.download_madium(LOG_PATH)
        except Exception as e:
            logf("Could not download Madium: %s" % e)
            return False
        out, notes = mc.build_full(data)
        if out is None:
            logf("Could not patch Madium: %s" % notes)
            return False
        bin_dir = os.path.join(sandbox or setup.DEFAULT_DIR, "Bin")
        os.makedirs(bin_dir, exist_ok=True)
        tmp = exe + ".new"
        with open(tmp, "wb") as f:
            f.write(out)
        os.replace(tmp, exe)
        logf("Madium installed.")
    if sandbox:
        return True
    try:
        setup.setup_autopatch(setup.install_dir_from_state(), LOG_PATH)
    except Exception as e:
        logf("AutoPatch: %s" % e)
    try:
        age = setup._heartbeat_age() if hasattr(setup, "_heartbeat_age") else None
        if age is not None and age < 30:
            logf("Auto-patch watcher: running.")
        else:
            logf("Auto-patch watcher: not running yet. Open Madium and check the Crack panel, or run Installer-1.1.2-crack.exe as admin.")
    except Exception:
        pass
    return True


def ensure_roblox(logf, sandbox=None):
    if not sandbox and hasattr(setup, "app_outdated") and setup.app_outdated(logf):
        return False
    logf("Looking for Roblox...")
    roots = [os.path.join(sandbox, "Versions")] if sandbox else None
    if setup.patch_roblox(LOG_PATH, roots=roots, apply_system=not sandbox):
        logf("Roblox patched.")
        if not sandbox:
            try:
                import madium_autopatch as ap
                ap._update_settings(**{"crack.roblox_missing": None})
            except Exception:
                pass
        return True
    if sandbox:
        return False
    try:
        info = setup._http_json(setup.VERSION_URL)
        vers = info.get("Versions", {})
        folder = vers.get("Roblox", "")
        if not folder:
            logf("Could not find the supported Roblox version.")
            return False
        url = "https://setup.rbxcdn.com/%s-RobloxPlayerInstaller.exe" % folder
        logf("Installing Roblox %s..." % vers.get("FileVersion", folder))
        tmp = os.path.join(os.environ.get("TEMP", "."), "RobloxPlayerInstaller.exe")
        try:
            import madium_autopatch as ap
            ap._update_settings(**{"crack.block_pause": time.time() + 900})
            ap._hosts_block(False)
        except Exception:
            pass
        data = setup._http_get(url, 600)
        with open(tmp, "wb") as f:
            f.write(data)
        subprocess.run([tmp], timeout=900, env=setup._child_env())
        time.sleep(3)
        try:
            import madium_autopatch as ap
            ap._update_settings(**{"crack.block_pause": 0})
        except Exception:
            pass
        if setup.patch_roblox(LOG_PATH):
            logf("Roblox installed and patched.")
            return True
        logf("Roblox is still not ready.")
        return False
    except Exception as e:
        logf("Roblox: %s" % e)
        return False


def start_madium():
    exe = madium_exe()
    if os.path.isfile(exe):
        try:
            subprocess.Popen([exe], cwd=os.path.dirname(exe), env=setup._child_env(), close_fds=True)
            return True
        except Exception:
            pass
    return False


def run_fix(logf, sandbox=None):
    logf("Closing Roblox and Madium...")
    if not sandbox:
        close_apps(logf)
    ok1 = ensure_madium(logf, sandbox)
    ok2 = ensure_roblox(logf, sandbox)
    if ok2 and not sandbox:
        try:
            n, freed = setup.trim_old_versions(LOG_PATH)
            if n:
                logf("Removed %d old Roblox version(s), freed %.1f MB." % (n, freed / 1048576.0))
        except Exception as e:
            logf("Old Roblox versions: %s" % e)
    if not sandbox:
        logf("Opening Madium...")
        start_madium()
    return ok1 and ok2


def run_gui():
    import tkinter as tk

    BG = "#0f1115"
    CARD = "#171a21"
    FG = "#f3f4f6"
    MUTED = "#9aa3b2"
    OK = "#22c55e"
    BAD = "#f59e0b"

    root = tk.Tk()
    root.title(TITLE)
    root.configure(bg=BG)
    root.geometry("560x420")
    root.minsize(520, 380)

    head = tk.Frame(root, bg=BG)
    head.pack(fill="x", padx=20, pady=(18, 6))
    tk.Label(head, text="Arreglar Madium", font=("Segoe UI", 18, "bold"), bg=BG, fg=FG).pack(anchor="w")
    tk.Label(head, text="One click: closes Roblox, fixes everything and opens Madium again.",
             font=("Segoe UI", 9), bg=BG, fg=MUTED).pack(anchor="w")

    status = tk.Label(root, text="Working...", font=("Segoe UI", 11, "bold"), bg=BG, fg=MUTED, anchor="w")
    status.pack(fill="x", padx=20, pady=(8, 4))

    box = tk.Text(root, height=12, font=("Consolas", 9), bg=CARD, fg=FG, relief="flat",
                  highlightbackground="#2a2f3a", highlightthickness=1, wrap="word")
    box.pack(fill="both", expand=True, padx=20, pady=(0, 16))
    box.configure(state="disabled")

    def logf(msg):
        log(msg)
        def add():
            box.configure(state="normal")
            box.insert("end", msg + "\n")
            box.see("end")
            box.configure(state="disabled")
        try:
            root.after(0, add)
        except Exception:
            pass

    def done(ok):
        if ok:
            status.configure(text="Done. Madium is opening.", fg=OK)
        else:
            status.configure(text="Done with warnings. Check the log above.", fg=BAD)

    def work():
        try:
            ok = run_fix(logf)
        except Exception as e:
            logf("Error: %s" % e)
            ok = False
        root.after(0, lambda: done(ok))

    threading.Thread(target=work, daemon=True).start()
    root.mainloop()


def main():
    global LOG_PATH
    if "--fix-test" in sys.argv:
        args = sys.argv
        out = args[args.index("--result-out") + 1] if "--result-out" in args else None
        sb = args[args.index("--dir") + 1] if "--dir" in args else None
        lines = []
        ok = False
        try:
            if sb:
                LOG_PATH = os.path.join(sb, "fix.log")
                setup.install_dir_from_state = lambda: sb
                setup.DEFAULT_DIR = sb
                setup.setup_autopatch = lambda *a, **k: True
            ok = run_fix(lines.append, sandbox=sb)
        except Exception as e:
            lines.append("Error: %s" % e)
        if out:
            import json
            with open(out, "w", encoding="utf-8") as f:
                json.dump({"ok": ok, "log": lines}, f, indent=2)
        return
    run_gui()


if __name__ == "__main__":
    main()
