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
CORE = os.path.join(HERE, "patcher", "madium_core.py")
JS = os.path.join(HERE, "crack_ui.js")
MARKER = "/*__MADIUM_CRACK_UI__*/"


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
    print("embedded", len(js.encode("utf-8")), "bytes (" + kind + ")")


if __name__ == "__main__":
    main()
