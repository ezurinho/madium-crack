#!/usr/bin/env python3
"""Replace the CRACK_UI_JS block in patcher/madium_core.py with crack_ui.js."""
import os
import re
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jsmin import minify_js

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = HERE if os.path.isdir(os.path.join(HERE, "patcher")) else os.path.dirname(HERE)
PATCHER = os.path.join(ROOT, "patcher")
CORE = os.path.join(PATCHER, "madium_core.py")
JS = os.path.join(ROOT, "crack_ui.js")
if not os.path.isfile(JS):
    JS = os.path.join(PATCHER, "crack_ui.js")
MARKER = "/*__MADIUM_CRACK_UI__*/"
SLOTS = {"4.1.3": 153483, "4.1.2": 152751, "4.1.1": 151398, "4.1.0": 135367}
ASSETS = os.environ.get("MADIUM_BUILD_ROOT") or ROOT
BACKUPS = {
    "4.1.3": os.path.join(ASSETS, "backups", "Madium-4.1.3.exe.orig"),
    "4.1.2": os.path.join(ASSETS, "backups", "Madium-4.1.2.exe.orig"),
    "4.1.1": os.path.join(ASSETS, "backups", "Madium-4.1.1.exe.orig"),
    "4.1.0": os.path.join(ASSETS, "backups", "Madium-c2d79e2ad732.exe.orig"),
}


def check_slots(js_bytes):
    """Check the embedded UI fits the compressed frontend asset slot of every supported build."""
    ok = js_bytes <= SLOTS["4.1.3"]
    if not ok:
        print("slot check: embedded JS %d > %d bytes" % (js_bytes, SLOTS["4.1.3"]))
    try:
        import importlib
        sys.path.insert(0, PATCHER)
        import madium_core as mc
        importlib.reload(mc)
        for tag, p in BACKUPS.items():
            if not os.path.isfile(p):
                print("slot %s: backup not found, skipped" % tag)
                continue
            out, notes = mc.build_full(open(p, "rb").read())
            if out is None:
                print("slot %s: build failed: %s" % (tag, notes))
                ok = False
                continue
            a, err = mc._read_asset(out)
            if a is None:
                print("slot %s: asset read failed: %s" % (tag, err))
                ok = False
                continue
            fit = a[2] <= SLOTS[tag]
            print("slot %s: %d / %d bytes (%s)%s" % (tag, a[2], SLOTS[tag], "OK" if fit else "TOO BIG", "" if fit else " -> trim CSS/JS"))
            if not fit:
                ok = False
    except Exception as e:
        print("slot check skipped:", e)
        if js_bytes > SLOTS["4.1.3"]:
            print("slot check: embedded JS %d > %d bytes" % (js_bytes, SLOTS["4.1.3"]))
            ok = False
    return ok


def esbuild_js(js):
    exe = shutil.which("esbuild")
    cmd = [exe] if exe else ["npx.cmd" if os.name == "nt" else "npx", "--yes", "esbuild@0.25.0"]
    tmp = tempfile.mkdtemp(prefix="madium_min_")
    src = os.path.join(tmp, "in.js")
    out = os.path.join(tmp, "out.js")
    with open(src, "w", encoding="utf-8", newline="\n") as f:
        f.write(js)
    cmd += [src, "--minify", "--target=es2020", "--charset=utf8", "--log-level=error", "--outfile=" + out]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    except Exception as e:
        print("esbuild failed:", e)
        return None
    if r.returncode != 0 or not os.path.exists(out):
        print("esbuild error:", (r.stderr or "").strip()[:300])
        return None
    res = open(out, encoding="utf-8").read().strip()
    shutil.rmtree(tmp, ignore_errors=True)
    return res


def main():
    src = open(CORE, encoding="utf-8").read()
    old_src = src
    js = open(JS, encoding="utf-8").read()
    assert "'''" not in js
    js = "\n".join(l.strip() for l in js.splitlines() if l.strip())
    mini = esbuild_js(js)
    if mini:
        js = mini
        kind = "esbuild"
    else:
        js = minify_js(js)
        kind = "jsmin"
    if not js.startswith(MARKER):
        js = MARKER + js
    assert "'''" not in js
    assert not js.rstrip().endswith("\\")
    m = re.search(r"CRACK_UI_JS = r'''.*?'''\n", src, re.S)
    assert m, "CRACK_UI_JS block not found"
    src = src[:m.start()] + "CRACK_UI_JS = r'''" + js + "'''\n" + src[m.end():]
    open(CORE, "w", encoding="utf-8").write(src)
    n = len(js.encode("utf-8"))
    print("embedded", n, "bytes (" + kind + ")")
    if not check_slots(n):
        open(CORE, "w", encoding="utf-8").write(old_src)
        print("core restored (old UI kept)")
        sys.exit(1)


if __name__ == "__main__":
    main()
