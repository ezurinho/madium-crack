#!/usr/bin/env python3
"""Madium Setup (cracked): installs Madium 4.1.0 with the lifetime-patched exe and keeps auto-update working (autopatch task).

GUI: double-click MadiumCrackedSetup.exe.
CLI: MadiumCrackedSetup.exe --cli [--dir PATH] [--no-launch] [--no-shortcuts] [--no-autopatch] [--json]
"""
import datetime
import hashlib
import json
import os
import shutil
import subprocess
import sys
import threading
import zipfile

APP_TITLE = "Madium Setup"
EXPECTED_SHA = "f1232729e07246e57248f46e0367da7ab0f2c5a9904a420c91ae29d0ba80fd71"
DEFAULT_DIR = os.path.join(os.environ.get("LOCALAPPDATA", r"C:\Users\Administrator\AppData\Local"), "Madium")
NO_WINDOW = 0x08000000
AUTOPATCH_TASK = "MadiumAutoPatch"


def payload_path():
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, "payload.zip")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def make_shortcut(lnk_path, target, workdir, icon, desc="Open Madium"):
    ps = (
        "$s=(New-Object -ComObject WScript.Shell).CreateShortcut('%s');"
        "$s.TargetPath='%s';$s.WorkingDirectory='%s';$s.IconLocation='%s,0';$s.Description='%s';$s.Save()"
        % (lnk_path.replace("'", "''"), target.replace("'", "''"), workdir.replace("'", "''"),
           icon.replace("'", "''"), desc.replace("'", "''"))
    )
    subprocess.run(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps],
                   capture_output=True, creationflags=NO_WINDOW, timeout=30)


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


def _task_xml(task_name, vbs_path, user):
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
        '      <Command>wscript.exe</Command>\n'
        '      <Arguments>//nologo "%s"</Arguments>\n'
        '    </Exec>\n'
        '  </Actions>\n'
        '</Task>\n'
    ) % (now, user, task_name, user, now, vbs_path)


def setup_autopatch(target_dir, task_name=AUTOPATCH_TASK, log=print):
    ap_dir = os.path.join(target_dir, "AutoPatch")
    script = os.path.join(ap_dir, "madium_autopatch.py")
    core = os.path.join(ap_dir, "madium_core.py")
    if not (os.path.isfile(script) and os.path.isfile(core)):
        log("Auto-update warning: autopatch files missing in %s" % ap_dir)
        return {"ok": False, "error": "autopatch files missing"}
    pythonw = find_pythonw()
    if not pythonw:
        log("Auto-update warning: pythonw.exe not found")
        return {"ok": False, "error": "pythonw not found"}
    vbs = os.path.join(ap_dir, "madium-autopatch.vbs")
    with open(vbs, "w", encoding="utf-8") as f:
        f.write('Set sh = CreateObject("WScript.Shell")\r\n')
        f.write('sh.Run """%s"" ""%s""", 0, False\r\n' % (pythonw, script))
    user = "%s\\%s" % (os.environ.get("USERDOMAIN", ""), os.environ.get("USERNAME", ""))
    xml_path = os.path.join(ap_dir, "madium-autopatch-task.xml")
    with open(xml_path, "w", encoding="utf-16") as f:
        f.write(_task_xml(task_name, vbs, user))
    r = subprocess.run(["schtasks", "/Create", "/TN", task_name, "/XML", xml_path, "/F"],
                       capture_output=True, creationflags=NO_WINDOW, timeout=60)
    if r.returncode != 0:
        msg = (r.stderr or r.stdout).decode("utf-8", "replace").strip()
        log("Auto-update warning: task register failed (%s)" % msg)
        return {"ok": False, "error": "schtasks create failed"}
    q = subprocess.run(["schtasks", "/Query", "/TN", task_name],
                       capture_output=True, creationflags=NO_WINDOW, timeout=60)
    if q.returncode != 0:
        log("Auto-update warning: task not found after register")
        return {"ok": False, "error": "task not found"}
    log("Auto-update: task %s registered (every 2 min + at logon)" % task_name)
    try:
        subprocess.run(["wscript.exe", "//nologo", vbs], creationflags=NO_WINDOW, timeout=30)
        log("Auto-update: autopatch watcher started (hidden)")
    except Exception as e:
        log("Auto-update warning: watcher start failed: %s" % e)
    return {"ok": True, "task": task_name, "vbs": vbs, "script": script, "pythonw": pythonw}


def install(target_dir, shortcuts=True, launch=False, log=print, autopatch=True):
    target_dir = os.path.abspath(target_dir)
    log("Install folder: %s" % target_dir)
    os.makedirs(target_dir, exist_ok=True)
    bin_dir = os.path.join(target_dir, "Bin")
    os.makedirs(bin_dir, exist_ok=True)
    exe = os.path.join(bin_dir, "Madium.exe")
    if os.path.exists(exe):
        try:
            os.rename(exe, exe + ".old")
            log("Existing Madium.exe moved to Madium.exe.old (it was running)")
        except Exception:
            pass
    log("Extracting Madium files...")
    with zipfile.ZipFile(payload_path()) as z:
        z.extractall(target_dir)
    try:
        old = exe + ".old"
        if os.path.exists(old):
            os.remove(old)
    except Exception:
        pass
    state = {
        "softwareVersion": "4.1.0",
        "robloxVersion": "version-52ce6b53b208434f",
        "installationComplete": True,
        "installLocation": target_dir,
        "betaManifestId": None,
        "excludeFromDefender": True,
        "createStartMenuShortcut": True,
        "installerVersion": "1.1.2",
        "updatedAt": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
    }
    with open(os.path.join(target_dir, "Installer", "install-state.json"), "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)
    if shortcuts:
        try:
            launcher = os.path.join(target_dir, "Installer", "MadiumInstaller.exe")
            start = os.path.join(os.environ.get("APPDATA", ""), r"Microsoft\Windows\Start Menu\Programs\Madium.lnk")
            desk = os.path.join(os.environ.get("USERPROFILE", ""), "Desktop", "Madium.lnk")
            make_shortcut(start, launcher, os.path.dirname(launcher), launcher)
            make_shortcut(desk, launcher, os.path.dirname(launcher), launcher)
            log("Shortcuts created (Start Menu + Desktop)")
        except Exception as e:
            log("Shortcut warning: %s" % e)
    ap = None
    if autopatch:
        ap = setup_autopatch(target_dir, log=log)
    got = sha256_file(exe)
    ok = got == EXPECTED_SHA
    log("Installed exe sha256: %s" % got)
    log("Verification: %s" % ("OK - cracked Madium installed (lifetime, made by Ezur746)" if ok else "FAILED - sha mismatch"))
    if ok and launch:
        try:
            subprocess.Popen([exe], cwd=bin_dir)
            log("Madium launched")
        except Exception as e:
            log("Launch warning: %s" % e)
    return {"ok": ok, "dir": target_dir, "sha256": got, "autopatch": ap}


def run_cli(argv):
    target = DEFAULT_DIR
    shortcuts = True
    launch = False
    as_json = False
    autopatch = True
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--dir" and i + 1 < len(argv):
            target = argv[i + 1]
            i += 2
            continue
        if a == "--no-shortcuts":
            shortcuts = False
        elif a == "--no-launch":
            launch = False
        elif a == "--launch":
            launch = True
        elif a == "--no-autopatch":
            autopatch = False
        elif a == "--json":
            as_json = True
        i += 1
    lines = []
    res = install(target, shortcuts=shortcuts, launch=launch, log=lines.append, autopatch=autopatch)
    res["log"] = lines
    if as_json:
        print(json.dumps(res, indent=2))
    else:
        for line in lines:
            print(line)
    return 0 if res.get("ok") else 1


def resource_path(name):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, name)


def run_gui():
    import tkinter as tk
    from tkinter import filedialog

    BG = "#0d0d0d"
    CARD = "#141414"
    FG = "#f5f5f7"
    MUTED = "#a3a3aa"
    FAINT = "#5b5b62"
    BORDER = "#2a2a2f"
    ACCENT = "#f5f5f7"
    ACCENT_FG = "#0d0d0d"
    OK = "#6ee7a0"
    BAD = "#e86464"

    root = tk.Tk()
    root.title("Madium Setup")
    root.configure(bg=BG)
    root.geometry("600x500")
    root.minsize(560, 460)
    try:
        root.iconbitmap(resource_path("madium.ico"))
    except Exception:
        pass

    header = tk.Frame(root, bg=BG)
    header.pack(fill="x", padx=22, pady=(20, 10))
    try:
        logo_img = tk.PhotoImage(file=resource_path("madium_logo_big.png")).subsample(4, 4)
        logo_lbl = tk.Label(header, image=logo_img, bg=BG)
        logo_lbl.image = logo_img
        logo_lbl.pack(side="left", padx=(0, 14))
    except Exception:
        pass
    titles = tk.Frame(header, bg=BG)
    titles.pack(side="left", fill="x")
    tk.Label(titles, text="Madium", font=("Segoe UI", 20, "bold"), bg=BG, fg=FG).pack(anchor="w")
    tk.Label(titles, text="Welcome to Madium", font=("Segoe UI", 10), bg=BG, fg=MUTED).pack(anchor="w")
    tk.Label(titles, text="Setup 1.1.2 \u00b7 made by Ezur746", font=("Segoe UI", 8), bg=BG, fg=FAINT).pack(anchor="w")

    card = tk.Frame(root, bg=CARD, highlightbackground=BORDER, highlightthickness=1)
    card.pack(fill="x", padx=22, pady=6)
    tk.Label(card, text="Install folder", font=("Segoe UI", 9), bg=CARD, fg=MUTED).pack(anchor="w", padx=14, pady=(12, 3))
    row = tk.Frame(card, bg=CARD)
    row.pack(fill="x", padx=14, pady=(0, 10))
    dir_var = tk.StringVar(value=DEFAULT_DIR)
    entry = tk.Entry(row, textvariable=dir_var, font=("Segoe UI", 9), bg="#1e1e1e", fg=FG, insertbackground=FG,
                     relief="flat", highlightbackground=BORDER, highlightcolor=MUTED, highlightthickness=1)
    entry.pack(side="left", fill="x", expand=True, ipady=5)

    def browse():
        d = filedialog.askdirectory(title="Choose install folder", initialdir=os.path.dirname(dir_var.get()) or DEFAULT_DIR)
        if d:
            dir_var.set(d)

    tk.Button(row, text="Browse...", font=("Segoe UI", 9), bg="#2a2a2f", fg=FG, activebackground="#3a3a40",
              activeforeground=FG, relief="flat", padx=12, pady=5, command=browse, cursor="hand2").pack(side="left", padx=(8, 0))

    launch_var = tk.BooleanVar(value=True)
    tk.Checkbutton(card, text="Launch Madium after install", variable=launch_var, font=("Segoe UI", 9),
                   bg=CARD, fg=FG, activebackground=CARD, activeforeground=FG, selectcolor="#1e1e1e",
                   highlightthickness=0, bd=0).pack(anchor="w", padx=12, pady=(0, 10))

    btns = tk.Frame(root, bg=BG)
    btns.pack(fill="x", padx=22, pady=(4, 8))
    install_btn = tk.Button(btns, text="Install Madium", font=("Segoe UI", 10, "bold"), bg=ACCENT, fg=ACCENT_FG,
                            activebackground="#ffffff", activeforeground=ACCENT_FG, relief="flat", padx=18, pady=9, cursor="hand2")
    install_btn.pack(side="left")
    status_lbl = tk.Label(btns, text="", font=("Segoe UI", 10, "bold"), bg=BG, fg=MUTED)
    status_lbl.pack(side="left", padx=(12, 0))

    log_box = tk.Text(root, height=9, font=("Consolas", 9), bg=CARD, fg="#d0d0d5", relief="flat",
                      highlightbackground=BORDER, highlightthickness=1, wrap="word", insertbackground=FG)
    log_box.pack(fill="both", expand=True, padx=22, pady=(0, 16))
    log_box.configure(state="disabled")

    def log(msg):
        log_box.configure(state="normal")
        log_box.insert("end", msg + "\n")
        log_box.see("end")
        log_box.configure(state="disabled")

    def do_install():
        install_btn.configure(state="disabled")
        status_lbl.configure(text="Installing...", fg=MUTED)
        target = dir_var.get().strip() or DEFAULT_DIR
        log("--- Installing ---")

        def work():
            try:
                res = install(target, shortcuts=True, launch=bool(launch_var.get()), log=log)
            except Exception as e:
                res = {"ok": False, "error": str(e)}
                log("ERROR: %s" % e)
            root.after(0, lambda: done(res))

        threading.Thread(target=work, daemon=True).start()

    def done(res):
        install_btn.configure(state="normal")
        if res.get("ok"):
            status_lbl.configure(text="Installed - lifetime + auto-update", fg=OK)
        else:
            status_lbl.configure(text="Failed", fg=BAD)

    install_btn.configure(command=do_install)
    log("Ready when you are.")
    root.mainloop()


if __name__ == "__main__":
    if "--cli" in sys.argv or "--json" in sys.argv or "--dir" in sys.argv:
        sys.exit(run_cli(sys.argv[1:]))
    run_gui()
