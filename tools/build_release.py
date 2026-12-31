#!/usr/bin/env python3
"""Build the Madium Crack release from this repo checkout.

Needs the build workspace (originals in backups/, original_installer assets and pyi_run.py).
Usage:
  python tools\\build_release.py --root PATH\\to\\madium-crack [--repo PATH] [steps...]
Steps (default: all): embed patch autopatch wrapper patcher patchercli fix hashes
"""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_REPO = os.path.dirname(HERE)
NO_WINDOW = 0x08000000
LOW = 0x00004000
FLAGS = NO_WINDOW | LOW


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def rl_running():
    try:
        r = subprocess.run(["tasklist", "/FI", "IMAGENAME eq RocketLeague.exe", "/NH"],
                           capture_output=True, text=True, creationflags=NO_WINDOW, timeout=30)
        return "rocketleague.exe" in (r.stdout or "").lower()
    except Exception:
        return False


def run_step(name, cmd, log_path, out_path=None):
    if rl_running():
        raise SystemExit("ABORT: RocketLeague.exe is running (step %s)" % name)
    t0 = time.time()
    with open(log_path, "w", encoding="utf-8") as f:
        r = subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT, creationflags=FLAGS)
    size = os.path.getsize(out_path) if out_path and os.path.isfile(out_path) else 0
    print("%s rc=%s t=%.1fs size=%s" % (name, r.returncode, time.time() - t0, size))
    if r.returncode != 0:
        raise SystemExit("%s failed (see %s)" % (name, log_path))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.dirname(DEFAULT_REPO))
    ap.add_argument("--repo", default=DEFAULT_REPO)
    ap.add_argument("steps", nargs="*")
    a = ap.parse_args()
    root = os.path.abspath(a.root)
    repo = os.path.abspath(a.repo)
    steps = a.steps or ["embed", "patch", "autopatch", "wrapper", "patcher", "patchercli", "fix", "hashes"]
    py = sys.executable
    pyi = os.path.join(root, "pyi_run.py")
    orig_dir = os.path.join(root, "original_installer")
    core_dir = os.path.join(repo, "patcher")
    sys.path.insert(0, core_dir)
    import madium_core as mc
    ver = mc.CRACK_VERSION
    tag = "v" + ver.replace(".", "")
    print("build", ver, "root", root, "repo", repo)

    if "embed" in steps:
        if rl_running():
            raise SystemExit("ABORT: RocketLeague.exe is running (step embed)")
        env = dict(os.environ)
        env["MADIUM_BUILD_ROOT"] = root
        r = subprocess.run([py, os.path.join(core_dir, "embed_ui.py")], cwd=repo, creationflags=FLAGS, env=env)
        if r.returncode != 0:
            raise SystemExit("embed_ui failed")
        import importlib
        importlib.reload(mc)

    if "patch" in steps:
        out = {}
        for btag, orig, limit in [
            ("4.1.2", "Madium-4.1.2.exe.orig", 152751),
            ("4.1.1", "Madium-4.1.1.exe.orig", 151398),
            ("4.1.0", "Madium-c2d79e2ad732.exe.orig", 135367),
        ]:
            d = open(os.path.join(root, "backups", orig), "rb").read()
            p, notes = mc.build_full(d)
            assert p is not None, (btag, notes)
            v = mc.verify(p)
            asset, err = mc._read_asset(p)
            assert asset is not None, err
            assert asset[2] <= limit, (btag, "asset too big: %d > %d" % (asset[2], limit))
            cache = os.path.join(root, "out_%s_%s_patched.bin" % (btag.replace(".", ""), tag))
            open(cache, "wb").write(p)
            js = asset[3]
            for marker in ["crack v" + ver, "data-mc=\"v-update\"", "Update check: latest v", "Auto-patch: running",
                           "Agent: all good", "Repair everything", "Copy diagnostics", "Pause 1 h"]:
                assert marker in js, btag + " missing " + marker
            assert ("1.23.1" not in js) if ver != "1.23.1" else True
            out[btag] = {"sha256": v["sha256"], "asset": asset[2], "verify": v, "notes": notes}
            print(btag, v["sha256"], "asset", asset[2], "/", limit)
            assert v["pe_valid"] and v["app_build"] == btag, (btag, v)
        json.dump(out, open(os.path.join(root, tag + "_exe_shas.json"), "w", encoding="utf-8"), indent=2)
        print("saved", tag + "_exe_shas.json")

    if "autopatch" in steps:
        out = os.path.join(orig_dir, "dist_ap", "MadiumAutoPatch.exe")
        cmd = [py, pyi, "--noconfirm", "--onefile", "--windowed", "--name", "MadiumAutoPatch",
               "--paths", core_dir,
               "--distpath", os.path.join(orig_dir, "dist_ap"), "--workpath", os.path.join(orig_dir, "build_ap"),
               "--specpath", os.path.join(orig_dir, "build_ap"),
               os.path.join(repo, "autopatch", "madium_autopatch.py")]
        run_step("autopatch", cmd, os.path.join(root, "build_ap_%s.log" % tag), out)

    if "wrapper" in steps:
        out = os.path.join(orig_dir, "dist", "Installer-1.1.2.exe")
        cmd = [py, pyi, "--noconfirm", "--onefile", "--windowed", "--uac-admin", "--name", "Installer-1.1.2",
               "--icon", os.path.join(orig_dir, "installer_original.ico"),
               "--version-file", os.path.join(orig_dir, "version_info.txt"),
               "--paths", core_dir,
               "--distpath", os.path.join(orig_dir, "dist"), "--workpath", os.path.join(orig_dir, "build"),
               "--specpath", os.path.join(orig_dir, "build"),
               "--add-data", os.path.join(orig_dir, "official_app.zip") + ";.",
               "--add-data", os.path.join(repo, "autopatch", "madium_autopatch.py") + ";.",
               "--add-data", os.path.join(core_dir, "madium_core.py") + ";.",
               "--add-data", os.path.join(orig_dir, "dist_ap", "MadiumAutoPatch.exe") + ";.",
               os.path.join(repo, "official", "MadiumOfficialSetup.py")]
        run_step("wrapper", cmd, os.path.join(root, "build_wrapper_%s.log" % tag), out)

    if "patcher" in steps or "patchercli" in steps:
        for step in ("MadiumPatcher", "MadiumPatcherCLI"):
            if ("patcher" in steps) != (step == "MadiumPatcher") and ("patchercli" in steps) != (step == "MadiumPatcherCLI"):
                continue
            out = os.path.join(root, "patcher", "dist", step + ".exe")
            extra = ["--windowed"] if step == "MadiumPatcher" else ["--console"]
            cmd = [py, pyi, "--noconfirm", "--onefile"] + extra + ["--name", step,
                   "--distpath", os.path.join(root, "patcher", "dist"),
                   "--workpath", os.path.join(root, "patcher", "build"),
                   "--specpath", os.path.join(root, "patcher", "build"),
                   "--add-data", os.path.join(orig_dir, "dist_ap", "MadiumAutoPatch.exe") + ";.",
                   "--add-data", os.path.join(repo, "autopatch", "madium_autopatch.py") + ";.",
                   "--add-data", os.path.join(core_dir, "madium_core.py") + ";.",
                   os.path.join(core_dir, "MadiumPatcher.py")]
            run_step(step, cmd, os.path.join(root, "build_%s_%s.log" % (step, tag)), out)

    if "fix" in steps:
        out = os.path.join(root, "fix", "dist", "Arreglar-Madium.exe")
        cmd = [py, pyi, "--noconfirm", "--onefile", "--windowed", "--uac-admin", "--name", "Arreglar-Madium",
               "--icon", os.path.join(root, "madium.ico"),
               "--paths", core_dir, "--paths", os.path.join(repo, "official"),
               "--distpath", os.path.join(root, "fix", "dist"), "--workpath", os.path.join(root, "fix", "build"),
               "--specpath", os.path.join(root, "fix", "build"),
               "--add-data", os.path.join(orig_dir, "dist_ap", "MadiumAutoPatch.exe") + ";.",
               "--add-data", os.path.join(repo, "autopatch", "madium_autopatch.py") + ";.",
               "--add-data", os.path.join(core_dir, "madium_core.py") + ";.",
               os.path.join(repo, "fix", "madium_fix.py")]
        run_step("fix", cmd, os.path.join(root, "build_Arreglar-Madium_%s.log" % tag), out)

    if "hashes" in steps:
        files = {
            "MadiumAutoPatch.exe": os.path.join(orig_dir, "dist_ap", "MadiumAutoPatch.exe"),
            "Installer-1.1.2.exe": os.path.join(orig_dir, "dist", "Installer-1.1.2.exe"),
            "MadiumPatcher.exe": os.path.join(root, "patcher", "dist", "MadiumPatcher.exe"),
            "MadiumPatcherCLI.exe": os.path.join(root, "patcher", "dist", "MadiumPatcherCLI.exe"),
            "Arreglar-Madium.exe": os.path.join(root, "fix", "dist", "Arreglar-Madium.exe"),
            "madium_core.py": os.path.join(core_dir, "madium_core.py"),
            "madium_autopatch.py": os.path.join(repo, "autopatch", "madium_autopatch.py"),
            "madium_fix.py": os.path.join(repo, "fix", "madium_fix.py"),
            "MadiumOfficialSetup.py": os.path.join(repo, "official", "MadiumOfficialSetup.py"),
            "crack_ui.js": os.path.join(core_dir, "crack_ui.js"),
            "MadiumPatcher.py": os.path.join(core_dir, "MadiumPatcher.py"),
            "embed_ui.py": os.path.join(core_dir, "embed_ui.py"),
        }
        out = {}
        for name, p in files.items():
            d = open(p, "rb").read()
            out[name] = {"size": len(d), "sha256": hashlib.sha256(d).hexdigest(), "md5": hashlib.md5(d).hexdigest()}
            print(name, len(d), out[name]["sha256"][:16])
        json.dump(out, open(os.path.join(root, tag + "_build_hashes.json"), "w", encoding="utf-8"), indent=2)
        print("written", tag + "_build_hashes.json")


if __name__ == "__main__":
    main()
